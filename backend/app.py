"""FastAPI application unifying ALTTPR seed generation, RetroArch launch, SNI, and Dunka Tracker."""

from __future__ import annotations

import asyncio
import json
import re
import time
from contextlib import asynccontextmanager
from pathlib import Path
from typing import Any

import websockets
from fastapi import FastAPI, HTTPException, Query, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import HTMLResponse, PlainTextResponse, RedirectResponse, Response
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

from .alttpr_offline import AlttprOfflineGenerator
from .alttpr_online import (
    AlttprOnlineClient,
    OnlineSeedOptions,
    get_community_presets,
)
from .config import (
    AppPaths,
    AppSettings,
    CosmeticFavorites,
    CosmeticsConfig,
    CosmeticsRandomizeConfig,
    load_app_settings,
    resolve_cosmetics,
    save_app_settings,
)
from .i18n import normalize_lang, tr
from .options_help import get_options_help
from .retroarch_launcher import RetroArchLauncher
from .rom_manager import find_base_rom, inspect_rom_file
from .sni_service import SniService
from .storage import (
    SeedRecord,
    UserPreset,
    add_history_record,
    delete_history_record,
    delete_user_preset,
    load_history,
    load_user_presets,
    upsert_user_preset,
)
from .tracker_service import (
    build_dunka_tracker_query,
    build_tracker_urls,
    detect_lan_ip,
    get_patched_autot_js,
    get_patched_tracker_html,
    get_patched_tracker_index_html,
    probe_retroarch_udp,
    render_qr_svg,
    resolve_dunka_sprite,
)
from .updater_service import SafeUpdaterService, load_installed_versions


class GenerateRequest(BaseModel):
    """Unified seed generation payload supporting online, offline, batch count, and random cosmetics."""

    mode: str = "auto"  # auto (online -> offline fallback), online, offline
    door_shuffle: str = "vanilla"  # used when mode == offline
    count: int = Field(default=1, ge=1, le=20)
    launch_after: bool = False
    options: OnlineSeedOptions = Field(default_factory=OnlineSeedOptions)
    cosmetics_random: CosmeticsRandomizeConfig | None = None
    cosmetic_favorites: CosmeticFavorites | None = None


class RetrieveHashRequest(BaseModel):
    hash_or_url: str
    cosmetics: CosmeticsConfig = Field(default_factory=CosmeticsConfig)
    cosmetics_random: CosmeticsRandomizeConfig | None = None
    launch_after: bool = False


class DailyRequest(BaseModel):
    cosmetics: CosmeticsConfig = Field(default_factory=CosmeticsConfig)
    cosmetics_random: CosmeticsRandomizeConfig | None = None
    launch_after: bool = False


class LaunchRequest(BaseModel):
    rom_path: str
    seed_id: str = ""


class SavePresetRequest(BaseModel):
    id: str = ""
    name: str
    description: str = ""
    settings: dict[str, Any]


class ApplyUpdatesRequest(BaseModel):
    targets: list[str] | None = None
    force: bool = False


def create_app(data_dir: Path | None = None) -> FastAPI:
    paths = AppPaths(data_dir=data_dir)
    paths.ensure_dirs()
    online_client = AlttprOnlineClient(paths)
    offline_gen = AlttprOfflineGenerator(paths)
    sni_service = SniService(paths)
    ra_launcher = RetroArchLauncher(paths)
    updater_service = SafeUpdaterService(paths, online_client, sni_service)
    active_seed_state: dict[str, Any] = {"seed": None}
    last_active_seed_path = paths.data_dir / "last_active_seed.json"

    def _set_active_seed(seed_dict: dict[str, Any] | None) -> None:
        active_seed_state["seed"] = seed_dict
        if seed_dict and seed_dict.get("id"):
            try:
                paths.ensure_dirs()
                last_active_seed_path.write_text(
                    json.dumps({"id": seed_dict.get("id"), "hash": seed_dict.get("hash", "")}),
                    encoding="utf-8",
                )
            except Exception:
                pass

    def _active_seed_key() -> str:
        active = active_seed_state.get("seed") or {}
        raw = active.get("hash") or active.get("id") or active.get("filename") or ""
        return re.sub(r"[^a-zA-Z0-9_.-]+", "_", str(raw))[:64] if raw else ""

    progress_state: dict[str, Any] = {
        "running": False,
        "current": 0,
        "total": 0,
        "message": "",
    }

    @asynccontextmanager
    async def lifespan(_app: FastAPI):
        settings = load_app_settings(paths)
        history = load_history(paths)
        chosen = None
        if last_active_seed_path.exists():
            try:
                saved = json.loads(last_active_seed_path.read_text(encoding="utf-8"))
                saved_id = saved.get("id", "")
                if saved_id:
                    chosen = next((r for r in history if r.id == saved_id), None)
            except Exception:
                pass
        if chosen is None and history:
            chosen = history[0]
        if chosen is not None:
            active_seed_state["seed"] = chosen.model_dump()
        if settings.auto_start_sni:
            sni_service.start(settings)
        try:
            yield
        finally:
            sni_service.stop()

    app = FastAPI(title="ALTTPR Deck", version="1.1.0", lifespan=lifespan)
    app.add_middleware(
        CORSMiddleware,
        allow_origins=["*"],
        allow_methods=["*"],
        allow_headers=["*"],
    )

    def _resolve_base_rom(settings: AppSettings) -> Path:
        rom_info = find_base_rom(paths, settings.base_rom_path, lang=settings.ui_language)
        if not rom_info["valid"]:
            raise HTTPException(status_code=400, detail=rom_info["reason"])
        return Path(rom_info["path"])

    def _resolve_output_dir(settings: AppSettings) -> Path:
        out = Path(settings.roms_output_dir).expanduser() if settings.roms_output_dir else paths.roms_dir
        out.mkdir(parents=True, exist_ok=True)
        return out

    async def _resolve_seed_cosmetics(
        base: CosmeticsConfig,
        rand_cfg: CosmeticsRandomizeConfig | None,
        favorites: CosmeticFavorites | None,
        settings: AppSettings,
    ) -> CosmeticsConfig:
        effective_rand = rand_cfg or settings.cosmetics_random
        effective_fav = favorites or settings.cosmetic_favorites
        all_sprites: list[str] | None = None
        if effective_rand and effective_rand.sprite_mode == "all":
            catalog = await online_client.get_sprites()
            all_sprites = [str(s["name"]) for s in catalog if s.get("name")]
        return resolve_cosmetics(
            base=base,
            rand_cfg=effective_rand,
            favorites=effective_fav,
            all_sprite_names=all_sprites,
        )

    # ------------------------------------------------------------------
    # System status, settings & schema
    # ------------------------------------------------------------------

    @app.get("/api/status")
    async def get_status() -> dict[str, Any]:
        settings = load_app_settings(paths)
        lan_ip = detect_lan_ip()
        rom_info = find_base_rom(paths, settings.base_rom_path, lang=settings.ui_language)
        online_ok = await online_client.check_connectivity()
        sni_stat = sni_service.status()
        sni_devices = await sni_service.query_devices() if sni_stat["ws_reachable"] else []
        ra_stat = ra_launcher.status(settings)
        active_seed = active_seed_state.get("seed")
        active_sprite = resolve_dunka_sprite(
            paths,
            (active_seed or {}).get("cosmetics", {}).get("sprite") or settings.default_cosmetics.sprite,
        )
        tracker_urls = build_tracker_urls(
            lan_ip=lan_ip,
            web_port=settings.web_port,
            ws_port=settings.sni_ws_port,
            seed_settings=(active_seed or {}).get("settings"),
            sprite=active_sprite,
        )
        is_steam_deck = (
            Path("/home/deck").exists()
            or (Path("/etc/os-release").exists() and "steamos" in Path("/etc/os-release").read_text(errors="ignore").lower())
        )
        return {
            "lan_ip": lan_ip,
            "web_port": settings.web_port,
            "is_steam_deck": is_steam_deck,
            "online_available": online_ok,
            "offline_available": offline_gen.is_available(),
            "tracker_installed": (paths.tracker_dir / "tracker.html").exists(),
            "base_rom": rom_info,
            "sni": {**sni_stat, "devices": sni_devices},
            "retroarch": {**ra_stat, "udp_probe": probe_retroarch_udp(settings.retroarch_udp_port)},
            "active_seed": active_seed,
            "tracker_urls": tracker_urls,
        }

    @app.get("/api/settings")
    async def get_settings() -> dict[str, Any]:
        return load_app_settings(paths).model_dump()

    @app.get("/api/updates/versions")
    async def get_installed_versions() -> dict[str, Any]:
        return {"versions": load_installed_versions(paths)}

    @app.get("/api/updates/check")
    async def check_updates(lang: str | None = None) -> dict[str, Any]:
        eff_lang = normalize_lang(lang or load_app_settings(paths).ui_language)
        return await updater_service.check_updates(lang=eff_lang)

    @app.post("/api/updates/apply")
    async def apply_updates(req: ApplyUpdatesRequest, lang: str | None = None) -> dict[str, Any]:
        eff_lang = normalize_lang(lang or load_app_settings(paths).ui_language)
        return await updater_service.apply_updates(targets=req.targets, force=req.force, lang=eff_lang)

    @app.put("/api/settings")
    async def update_settings(new_settings: AppSettings) -> dict[str, Any]:
        save_app_settings(paths, new_settings)
        return new_settings.model_dump()

    @app.post("/api/rom/validate")
    async def validate_rom_endpoint(payload: dict[str, str]) -> dict[str, Any]:
        settings = load_app_settings(paths)
        raw_path = payload.get("path", "").strip()
        if not raw_path:
            return find_base_rom(paths, "", lang=settings.ui_language)
        info = inspect_rom_file(Path(raw_path).expanduser())
        if info["valid"]:
            settings.base_rom_path = info["path"]
            save_app_settings(paths, settings)
        return info

    @app.get("/api/schema")
    async def get_schema(refresh: bool = False, lang: str | None = None) -> dict[str, Any]:
        eff_lang = normalize_lang(lang or load_app_settings(paths).ui_language)
        schema = await online_client.get_schema(force_refresh=refresh)
        user_presets = [p.model_dump() for p in load_user_presets(paths)]
        return {
            "lang": eff_lang,
            "schema": schema,
            "community_presets": get_community_presets(eff_lang),
            "user_presets": user_presets,
            "help": get_options_help(eff_lang),
            "offline_door_shuffle": {
                "vanilla": tr(eff_lang, "door_vanilla"),
                "basic": tr(eff_lang, "door_basic"),
                "partitioned": tr(eff_lang, "door_partitioned"),
                "crossed": tr(eff_lang, "door_crossed"),
            },
        }

    @app.get("/api/help")
    async def get_help(lang: str | None = None) -> dict[str, Any]:
        eff_lang = normalize_lang(lang or load_app_settings(paths).ui_language)
        return {"lang": eff_lang, "help": get_options_help(eff_lang)}

    @app.get("/api/sprites")
    async def get_sprites(
        q: str = "",
        favorites_only: bool = False,
        limit: int = Query(default=120, ge=1, le=600),
        refresh: bool = False,
    ) -> dict[str, Any]:
        sprites = await online_client.get_sprites(force_refresh=refresh)
        if favorites_only:
            settings = load_app_settings(paths)
            fav_set = {name.lower() for name in settings.cosmetic_favorites.sprites}
            sprites = [s for s in sprites if str(s.get("name", "")).lower() in fav_set]
        if q.strip():
            needle = q.strip().lower()
            sprites = [
                s
                for s in sprites
                if needle in str(s.get("name", "")).lower()
                or needle in str(s.get("author", "")).lower()
                or any(needle in str(t).lower() for t in s.get("tags", []))
            ]
        return {"total": len(sprites), "sprites": sprites[:limit]}

    # ------------------------------------------------------------------
    # Presets
    # ------------------------------------------------------------------

    @app.post("/api/presets")
    async def save_preset(req: SavePresetRequest) -> dict[str, Any]:
        pid = req.id.strip() or re.sub(r"[^a-z0-9_-]+", "_", req.name.lower()).strip("_") or "custom"
        preset = UserPreset(
            id=pid,
            name=req.name.strip(),
            description=req.description.strip(),
            settings=req.settings,
        )
        presets = upsert_user_preset(paths, preset)
        return {"preset": preset.model_dump(), "user_presets": [p.model_dump() for p in presets]}

    @app.delete("/api/presets/{preset_id}")
    async def remove_preset(preset_id: str) -> dict[str, Any]:
        presets = delete_user_preset(paths, preset_id)
        return {"user_presets": [p.model_dump() for p in presets]}

    # ------------------------------------------------------------------
    # Seed Generation (Single & Batch, Online, Offline fallback, Daily, Hash)
    # ------------------------------------------------------------------

    @app.get("/api/generate/progress")
    async def get_generation_progress() -> dict[str, Any]:
        return dict(progress_state)

    @app.post("/api/generate")
    async def generate_seed(req: GenerateRequest) -> dict[str, Any]:
        settings = load_app_settings(paths)
        base_rom = _resolve_base_rom(settings)
        out_dir = _resolve_output_dir(settings)

        generated_records: list[SeedRecord] = []
        fallback_reason = ""

        lang = settings.ui_language
        progress_state.update(
            {
                "running": True,
                "current": 0,
                "total": req.count,
                "message": tr(lang, "gen_preparing", count=req.count),
            }
        )

        try:
            for idx in range(req.count):
                resolved_cosmetics = await _resolve_seed_cosmetics(
                    base=req.options.cosmetics,
                    rand_cfg=req.cosmetics_random,
                    favorites=req.cosmetic_favorites,
                    settings=settings,
                )
                seed_opts = req.options.model_copy(deep=True)
                seed_opts.cosmetics = resolved_cosmetics

                progress_state.update(
                    {
                        "current": idx + 1,
                        "total": req.count,
                        "message": tr(
                            lang,
                            "gen_step",
                            current=idx + 1,
                            total=req.count,
                            sprite=resolved_cosmetics.sprite,
                            heart_color=resolved_cosmetics.heart_color,
                        ),
                    }
                )

                used_mode = req.mode
                if used_mode == "offline" or (used_mode == "auto" and settings.prefer_offline):
                    result = await offline_gen.generate(
                        opts=seed_opts,
                        base_rom_path=base_rom,
                        output_dir=out_dir,
                        door_shuffle=req.door_shuffle,
                        lang=lang,
                    )
                elif used_mode == "online":
                    try:
                        result = await online_client.generate_and_patch(
                            opts=seed_opts,
                            base_rom_path=base_rom,
                            output_dir=out_dir,
                        )
                    except Exception as exc:
                        raise HTTPException(
                            status_code=502, detail=tr(lang, "err_alttpr_online", error=exc)
                        ) from exc
                else:
                    try:
                        result = await online_client.generate_and_patch(
                            opts=seed_opts,
                            base_rom_path=base_rom,
                            output_dir=out_dir,
                        )
                    except Exception as online_exc:
                        if not offline_gen.is_available():
                            raise HTTPException(
                                status_code=502,
                                detail=tr(lang, "err_online_and_offline_unavailable", error=online_exc),
                            ) from online_exc
                        fallback_reason = str(online_exc)
                        result = await offline_gen.generate(
                            opts=seed_opts,
                            base_rom_path=base_rom,
                            output_dir=out_dir,
                            door_shuffle=req.door_shuffle,
                            lang=lang,
                        )

                record = SeedRecord.model_validate(result)
                add_history_record(paths, record)
                generated_records.append(record)
        finally:
            progress_state.update({"running": False, "current": 0, "total": 0, "message": ""})

        primary = generated_records[0]
        _set_active_seed(primary.model_dump())

        launch_info = None
        if req.launch_after:
            if settings.auto_start_sni:
                sni_service.start(settings)
            launch_info = ra_launcher.launch(Path(primary.rom_path), settings)

        lan_ip = detect_lan_ip()
        tracker_urls = build_tracker_urls(
            lan_ip=lan_ip,
            web_port=settings.web_port,
            ws_port=settings.sni_ws_port,
            seed_settings=primary.settings,
        )

        return {
            "seed": primary.model_dump(),
            "seeds": [r.model_dump() for r in generated_records],
            "count": len(generated_records),
            "fallback_used": bool(fallback_reason),
            "fallback_reason": fallback_reason,
            "launch": launch_info,
            "tracker_urls": tracker_urls,
        }

    @app.post("/api/generate/daily")
    async def generate_daily(req: DailyRequest) -> dict[str, Any]:
        settings = load_app_settings(paths)
        base_rom = _resolve_base_rom(settings)
        out_dir = _resolve_output_dir(settings)
        cosmetics = await _resolve_seed_cosmetics(
            base=req.cosmetics,
            rand_cfg=req.cosmetics_random,
            favorites=None,
            settings=settings,
        )
        try:
            result = await online_client.daily_and_patch(
                base_rom_path=base_rom,
                output_dir=out_dir,
                cosmetics=cosmetics,
            )
        except Exception as exc:
            raise HTTPException(
                status_code=502, detail=tr(settings.ui_language, "err_daily", error=exc)
            ) from exc

        record = SeedRecord.model_validate(result)
        add_history_record(paths, record)
        _set_active_seed(record.model_dump())
        launch_info = ra_launcher.launch(Path(record.rom_path), settings) if req.launch_after else None
        return {"seed": record.model_dump(), "launch": launch_info}

    @app.post("/api/generate/hash")
    async def retrieve_by_hash(req: RetrieveHashRequest) -> dict[str, Any]:
        settings = load_app_settings(paths)
        base_rom = _resolve_base_rom(settings)
        out_dir = _resolve_output_dir(settings)
        cosmetics = await _resolve_seed_cosmetics(
            base=req.cosmetics,
            rand_cfg=req.cosmetics_random,
            favorites=None,
            settings=settings,
        )
        try:
            result = await online_client.retrieve_and_patch(
                hash_or_url=req.hash_or_url,
                base_rom_path=base_rom,
                output_dir=out_dir,
                cosmetics=cosmetics,
            )
        except Exception as exc:
            raise HTTPException(
                status_code=502, detail=tr(settings.ui_language, "err_retrieve_hash", error=exc)
            ) from exc

        record = SeedRecord.model_validate(result)
        add_history_record(paths, record)
        _set_active_seed(record.model_dump())
        launch_info = ra_launcher.launch(Path(record.rom_path), settings) if req.launch_after else None
        return {"seed": record.model_dump(), "launch": launch_info}

    # ------------------------------------------------------------------
    # History & RetroArch Launching
    # ------------------------------------------------------------------

    @app.get("/api/history")
    async def get_history() -> dict[str, Any]:
        records = load_history(paths)
        return {"items": [r.model_dump() for r in records]}

    @app.delete("/api/history/{seed_id}")
    async def remove_history(seed_id: str, delete_files: bool = True) -> dict[str, Any]:
        records = delete_history_record(paths, seed_id, delete_files=delete_files)
        return {"items": [r.model_dump() for r in records]}

    @app.get("/api/history/{seed_id}/spoiler")
    async def get_spoiler(seed_id: str) -> dict[str, Any]:
        records = load_history(paths)
        rec = next((r for r in records if r.id == seed_id), None)
        if not rec or not rec.spoiler_path or not Path(rec.spoiler_path).exists():
            lang = load_app_settings(paths).ui_language
            raise HTTPException(status_code=404, detail=tr(lang, "err_spoiler_unavailable"))
        raw = Path(rec.spoiler_path).read_text(encoding="utf-8", errors="replace")
        try:
            return {"format": "json", "content": json.loads(raw)}
        except Exception:
            return {"format": "text", "content": raw}

    @app.post("/api/launch")
    async def launch_game(req: LaunchRequest) -> dict[str, Any]:
        settings = load_app_settings(paths)
        if settings.auto_start_sni:
            sni_service.start(settings)
        if req.seed_id:
            records = load_history(paths)
            match = next((r for r in records if r.id == req.seed_id), None)
            if match:
                _set_active_seed(match.model_dump())
        try:
            info = ra_launcher.launch(Path(req.rom_path), settings)
        except Exception as exc:
            raise HTTPException(status_code=400, detail=str(exc)) from exc
        return info

    @app.get("/api/launch/status")
    async def launch_status() -> dict[str, Any]:
        return {"game_running": ra_launcher.is_running()}

    @app.post("/api/launch/stop")
    async def stop_game() -> dict[str, Any]:
        ra_launcher.stop()
        return {"stopped": True}

    # ------------------------------------------------------------------
    # SNI & Auto-Tracker LAN + QR
    # ------------------------------------------------------------------

    @app.post("/api/sni/start")
    async def start_sni() -> dict[str, Any]:
        return sni_service.start(load_app_settings(paths))

    @app.post("/api/sni/stop")
    async def stop_sni() -> dict[str, Any]:
        return sni_service.stop()

    @app.get("/api/tracker/info")
    async def get_tracker_info(layout: str = "V") -> dict[str, Any]:
        settings = load_app_settings(paths)
        lan_ip = detect_lan_ip()
        active_seed = active_seed_state.get("seed")
        active_sprite = resolve_dunka_sprite(
            paths,
            (active_seed or {}).get("cosmetics", {}).get("sprite") or settings.default_cosmetics.sprite,
        )
        urls = build_tracker_urls(
            lan_ip=lan_ip,
            web_port=settings.web_port,
            ws_port=settings.sni_ws_port,
            seed_settings=(active_seed or {}).get("settings"),
            sprite=active_sprite,
        )
        selected_url = {
            "V": urls["short_mobile_url"],
            "C": urls["short_compact_url"],
            "M": urls["short_desktop_url"],
            "config": urls["short_config_url"],
        }.get(layout, urls["short_mobile_url"])

        return {
            "lan_ip": lan_ip,
            "sni": sni_service.status(),
            "sni_devices": await sni_service.query_devices(),
            "retroarch_udp": probe_retroarch_udp(settings.retroarch_udp_port),
            "urls": urls,
            "selected_url": selected_url,
            "qr_svg": render_qr_svg(selected_url),
            "active_seed": active_seed,
        }

    # ------------------------------------------------------------------
    # Ultra-short bookmarkable redirect URLs for PC / Mobile / Tablet
    # ------------------------------------------------------------------

    def _redirect_to_tracker(layout: str) -> RedirectResponse:
        settings = load_app_settings(paths)
        active_seed = active_seed_state.get("seed")
        active_sprite = resolve_dunka_sprite(
            paths,
            (active_seed or {}).get("cosmetics", {}).get("sprite") or settings.default_cosmetics.sprite,
        )
        query = build_dunka_tracker_query(
            (active_seed or {}).get("settings"),
            ws_port=settings.sni_ws_port,
            map_layout=layout,
            sprite=active_sprite,
        )
        seed_key = (
            (active_seed or {}).get("hash")
            or (active_seed or {}).get("id")
            or (active_seed or {}).get("filename")
            or ""
        )
        if seed_key:
            safe_key = re.sub(r"[^a-zA-Z0-9_.-]+", "_", str(seed_key))[:64]
            query = f"{query}&seed={safe_key}"
        return RedirectResponse(url=f"/tracker/tracker.html?{query}", status_code=302)

    @app.get("/pc")
    @app.get("/t")
    async def short_pc_tracker() -> RedirectResponse:
        return _redirect_to_tracker("M")

    @app.get("/m")
    @app.get("/movil")
    async def short_mobile_tracker() -> RedirectResponse:
        return _redirect_to_tracker("V")

    @app.get("/c")
    @app.get("/tablet")
    async def short_compact_tracker() -> RedirectResponse:
        return _redirect_to_tracker("C")

    @app.get("/config")
    async def short_config_tracker() -> RedirectResponse:
        return RedirectResponse(url="/tracker/index.html", status_code=302)

    # ------------------------------------------------------------------
    # Same-Origin WebSocket Proxy -> local SNI (eliminates cross-port / Brave blocks)
    # ------------------------------------------------------------------

    @app.websocket("/ws/sni")
    async def ws_sni_proxy(client_ws: WebSocket) -> None:
        await client_ws.accept()
        settings = load_app_settings(paths)
        if not sni_service.is_running():
            sni_service.start(settings)

        upstream_url = f"ws://127.0.0.1:{settings.sni_ws_port}"
        sni_ws = None
        last_exc: Exception | None = None
        for _ in range(10):
            try:
                sni_ws = await websockets.connect(upstream_url, open_timeout=2, close_timeout=2)
                break
            except Exception as exc:
                last_exc = exc
                await asyncio.sleep(0.2)

        if sni_ws is None:
            try:
                await client_ws.close(code=1011, reason=f"SNI unreachable: {last_exc}")
            except Exception:
                pass
            return

        try:
            async with sni_ws:
                async def client_to_sni() -> None:
                    while True:
                        msg = await client_ws.receive()
                        if msg.get("type") == "websocket.disconnect":
                            break
                        if msg.get("text") is not None:
                            await sni_ws.send(msg["text"])
                        elif msg.get("bytes") is not None:
                            await sni_ws.send(msg["bytes"])

                async def sni_to_client() -> None:
                    async for data in sni_ws:
                        if isinstance(data, bytes):
                            await client_ws.send_bytes(data)
                        else:
                            await client_ws.send_text(data)

                t1 = asyncio.create_task(client_to_sni())
                t2 = asyncio.create_task(sni_to_client())
                done, pending = await asyncio.wait({t1, t2}, return_when=asyncio.FIRST_COMPLETED)
                for p in pending:
                    p.cancel()
                for d in done:
                    if not d.cancelled():
                        d.exception()
        except WebSocketDisconnect:
            pass
        except Exception:
            try:
                await client_ws.close(code=1011, reason="SNI proxy error")
            except Exception:
                pass

    @app.get("/api/tracker/qr.svg")
    async def get_tracker_qr(layout: str = "V") -> Response:
        settings = load_app_settings(paths)
        lan_ip = detect_lan_ip()
        active_seed = active_seed_state.get("seed")
        active_sprite = resolve_dunka_sprite(
            paths,
            (active_seed or {}).get("cosmetics", {}).get("sprite") or settings.default_cosmetics.sprite,
        )
        urls = build_tracker_urls(
            lan_ip=lan_ip,
            web_port=settings.web_port,
            ws_port=settings.sni_ws_port,
            seed_settings=(active_seed or {}).get("settings"),
            sprite=active_sprite,
        )
        target = {
            "V": urls["short_mobile_url"],
            "C": urls["short_compact_url"],
            "M": urls["short_desktop_url"],
            "config": urls["short_config_url"],
            "ui": urls["lan_ui_url"],
        }.get(layout, urls["short_mobile_url"])
        return Response(content=render_qr_svg(target), media_type="image/svg+xml")

    # ------------------------------------------------------------------
    # Persistent Tracker State (survives reloads, restarts, & syncs PC <-> Mobile)
    # ------------------------------------------------------------------

    tracker_states_path = paths.data_dir / "tracker_states.json"

    def _load_tracker_states() -> dict[str, Any]:
        if not tracker_states_path.exists():
            return {}
        try:
            raw = json.loads(tracker_states_path.read_text(encoding="utf-8"))
            return raw if isinstance(raw, dict) else {}
        except Exception:
            return {}

    def _save_tracker_states(store: dict[str, Any]) -> None:
        paths.ensure_dirs()
        # Keep the 30 most recently updated seeds
        if len(store) > 30:
            ordered = sorted(
                store.items(),
                key=lambda kv: float((kv[1] or {}).get("updated_at", 0)),
                reverse=True,
            )[:30]
            store = dict(ordered)
        tmp = tracker_states_path.with_suffix(".json.tmp")
        tmp.write_text(json.dumps(store, ensure_ascii=False), encoding="utf-8")
        tmp.replace(tracker_states_path)

    def _norm_state_key(key: str) -> str:
        cleaned = re.sub(r"[^a-zA-Z0-9_.-]+", "_", (key or "").strip())[:64]
        return cleaned or "default"

    @app.get("/api/tracker/state")
    async def get_tracker_state(key: str = "default") -> dict[str, Any]:
        norm = _norm_state_key(key)
        store = _load_tracker_states()
        entry = store.get(norm)
        # If opened with generic key 'default' and empty, fall back to active seed's saved state
        if not isinstance(entry, dict) and norm == "default":
            active_k = _active_seed_key()
            if active_k and isinstance(store.get(active_k), dict):
                entry = store[active_k]
                norm = active_k
        if not isinstance(entry, dict):
            return {"key": norm, "state": None, "updated_at": 0}
        return {
            "key": norm,
            "state": entry.get("state"),
            "updated_at": entry.get("updated_at", 0),
        }

    @app.put("/api/tracker/state")
    async def put_tracker_state(payload: dict[str, Any], key: str = "default") -> dict[str, Any]:
        norm = _norm_state_key(key)
        store = _load_tracker_states()
        now = time.time()
        state_obj = payload.get("state") if "state" in payload else payload
        store[norm] = {"state": state_obj, "updated_at": now}
        _save_tracker_states(store)
        return {"ok": True, "key": norm, "updated_at": now}

    @app.delete("/api/tracker/state")
    async def delete_tracker_state(key: str = "default") -> dict[str, Any]:
        norm = _norm_state_key(key)
        store = _load_tracker_states()
        removed = norm in store
        store.pop(norm, None)
        _save_tracker_states(store)
        return {"ok": True, "key": norm, "removed": removed}

    # ------------------------------------------------------------------
    # Self-hosted ALTTPR Community Tracker (Dunka) with LAN WS patching
    # ------------------------------------------------------------------

    @app.get("/tracker/alttpr-emo.css")
    async def tracker_emo_css() -> PlainTextResponse:
        css_path = paths.frontend_dir / "tracker_emo.css"
        if not css_path.exists():
            raise HTTPException(status_code=404, detail="tracker_emo.css missing")
        return PlainTextResponse(
            content=css_path.read_text(encoding="utf-8"),
            media_type="text/css",
            headers={"Cache-Control": "no-cache"},
        )

    @app.get("/tracker/alttpr-emo.js")
    async def tracker_emo_js() -> PlainTextResponse:
        js_path = paths.frontend_dir / "tracker_emo.js"
        if not js_path.exists():
            raise HTTPException(status_code=404, detail="tracker_emo.js missing")
        return PlainTextResponse(
            content=js_path.read_text(encoding="utf-8"),
            media_type="application/javascript",
            headers={"Cache-Control": "no-cache"},
        )

    @app.get("/tracker/js/autot.js")
    async def tracker_patched_autot() -> PlainTextResponse:
        if not (paths.tracker_dir / "js" / "autot.js").exists():
            raise HTTPException(
                status_code=404, detail=tr(load_app_settings(paths).ui_language, "err_tracker_not_installed")
            )
        return PlainTextResponse(
            content=get_patched_autot_js(paths),
            media_type="application/javascript",
        )

    @app.get("/tracker/index.html")
    async def tracker_patched_index() -> HTMLResponse:
        settings = load_app_settings(paths)
        if not (paths.tracker_dir / "index.html").exists():
            raise HTTPException(
                status_code=404, detail=tr(settings.ui_language, "err_tracker_not_installed")
            )
        return HTMLResponse(content=get_patched_tracker_index_html(paths, ws_port=settings.sni_ws_port))

    @app.get("/tracker/tracker.html")
    async def tracker_patched_page(lang: str | None = None) -> HTMLResponse:
        settings = load_app_settings(paths)
        if not (paths.tracker_dir / "tracker.html").exists():
            raise HTTPException(
                status_code=404, detail=tr(settings.ui_language, "err_tracker_not_installed")
            )
        eff_lang = normalize_lang(lang or settings.ui_language)
        return HTMLResponse(content=get_patched_tracker_html(paths, lang=eff_lang))

    if paths.tracker_dir.exists():
        app.mount("/tracker", StaticFiles(directory=str(paths.tracker_dir), html=True), name="tracker")

    if paths.frontend_dir.exists():
        app.mount("/", StaticFiles(directory=str(paths.frontend_dir), html=True), name="frontend")

    return app


app = create_app()
