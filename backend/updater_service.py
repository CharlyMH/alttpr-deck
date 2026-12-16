"""Safe staged updater with strict compatibility checks and rollback protection.

Never overwrites working vendor components until a staged download passes every
compatibility gate. If an upstream repo introduces breaking changes (removed CLI
flags, missing dependencies, changed Dunka tracker URL/WebSocket hooks, broken
SNI WebSocket protocol, or missing alttpr.com schema keys), the update is blocked
cleanly and reported to the user so nothing breaks on the Steam Deck.
"""

from __future__ import annotations

import asyncio
import io
import json
import os
import shutil
import socket
import subprocess
import sys
import tarfile
import time
import zipfile
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import httpx
import websockets

from .alttpr_online import ALTTPR_BASE_URL, AlttprOnlineClient
from .config import AppPaths, load_app_settings
from .i18n import tr
from .sni_service import SniService

GITHUB_API = "https://api.github.com"

OFFLINE_REPO = "aerinon/ALttPDoorRandomizer"
TRACKER_REPO = "bigdunka/alttptracker"
SNI_REPO = "alttpo/sni"

# Every CLI flag used by backend/alttpr_offline.py must remain present in --help
REQUIRED_OFFLINE_FLAGS = {
    "--rom",
    "--create_rom",
    "--outputpath",
    "--outputname",
    "--logic",
    "--mode",
    "--swords",
    "--goal",
    "--crystals_ganon",
    "--crystals_gt",
    "--accessibility",
    "--difficulty",
    "--item_functionality",
    "--shuffle",
    "--door_shuffle",
    "--shufflebosses",
    "--shuffleenemies",
    "--enemy_damage",
    "--enemy_health",
    "--spoiler",
    "--heartbeep",
    "--heartcolor",
    "--fastmenu",
    "--retro",
    "--mapshuffle",
    "--compassshuffle",
    "--keyshuffle",
    "--bigkeyshuffle",
    "--shufflepots",
    "--hints",
    "--race",
    "--pseudoboots",
    "--quickswap",
    "--disablemusic",
    "--msu_resume",
    "--reduce_flashing",
    "--shuffle_sfx",
    "--sprite",
}

# Exact hooks our Dunka tracker patcher and URL generator rely on
TRACKER_AUTOT_HOOK = 'host="ws://localhost:" + flags.trackingport'
TRACKER_URL_SIGNATURE = (
    "tracker.html?f={world}{entrance}{door}{overworld}{boss}{enemy}{unknown}{glitches}"
    "{shuffledmaps}{shuffledcompasses}{shuffledsmallkeys}{shuffledbigkeys}{shopsanity}"
    "{ambrosia}{nonprogressivebows}{activatedflute}{goal}{tower}{towercrystals}{ganon}"
    "{ganoncrystals}{swords}&d="
)

# Known top-level keys of alttpr.com/randomizer/settings
KNOWN_ALTTPR_SCHEMA_KEYS = {
    "presets",
    "glitches_required",
    "item_placement",
    "dungeon_items",
    "accessibility",
    "goals",
    "tower_open",
    "ganon_open",
    "world_state",
    "entrance_shuffle",
    "boss_shuffle",
    "enemy_shuffle",
    "pot_shuffle",
    "hints",
    "weapons",
    "item_pool",
    "item_functionality",
    "enemy_damage",
    "enemy_health",
    "spoilers",
}

REQUIRED_ALTTPR_SCHEMA_KEYS = KNOWN_ALTTPR_SCHEMA_KEYS - {"presets"}


def _versions_file(paths: AppPaths) -> Path:
    return paths.data_dir / "versions.json"


def load_installed_versions(paths: AppPaths) -> dict[str, Any]:
    vf = _versions_file(paths)
    if vf.exists():
        try:
            return json.loads(vf.read_text(encoding="utf-8"))
        except Exception:
            pass
    return {}


def save_installed_versions(paths: AppPaths, data: dict[str, Any]) -> None:
    paths.ensure_dirs()
    _versions_file(paths).write_text(json.dumps(data, indent=2), encoding="utf-8")


def _find_free_port() -> int:
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        s.bind(("127.0.0.1", 0))
        return int(s.getsockname()[1])


def _atomic_replace_dir(staged: Path, target: Path) -> None:
    """Replace target directory with staged directory, rolling back on error."""
    backup = target.with_name(f"{target.name}.bak_{int(time.time())}")
    moved_old = False
    try:
        if target.exists():
            shutil.move(str(target), str(backup))
            moved_old = True
        shutil.move(str(staged), str(target))
    except Exception:
        if moved_old and backup.exists() and not target.exists():
            shutil.move(str(backup), str(target))
        raise
    finally:
        if backup.exists():
            shutil.rmtree(backup, ignore_errors=True)


# ---------------------------------------------------------------------------
# Pure compatibility validators (easy to unit-test with breaking inputs!)
# ---------------------------------------------------------------------------


def validate_offline_staged_dir(
    staged_dir: Path, python_exe: str | None = None, lang: str = "en"
) -> tuple[bool, str]:
    """Verify staged ALttPDoorRandomizer runs and preserves every required CLI flag."""
    script = staged_dir / "DungeonRandomizer.py"
    if not script.exists():
        return False, tr(lang, "val_offline_missing_script")

    py = python_exe or sys.executable
    try:
        proc = subprocess.run(
            [py, str(script), "--help"],
            cwd=str(staged_dir),
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            timeout=25,
            check=False,
        )
    except Exception as exc:
        return False, tr(lang, "val_offline_help_error", error=exc)

    stdout = proc.stdout.decode("utf-8", errors="replace")
    stderr = proc.stderr.decode("utf-8", errors="replace")
    if proc.returncode != 0:
        detail = (stderr or stdout).strip()[:400]
        return False, tr(lang, "val_offline_startup_failed", detail=detail)

    missing_flags = sorted(flag for flag in REQUIRED_OFFLINE_FLAGS if flag not in stdout)
    if missing_flags:
        return False, tr(lang, "val_offline_missing_flags", flags=", ".join(missing_flags))

    return True, tr(lang, "val_offline_ok")


def validate_tracker_staged_dir(staged_dir: Path, lang: str = "en") -> tuple[bool, str]:
    """Verify staged Dunka ALTTPR Community Tracker preserves WebSocket and URL flag hooks."""
    required_files = ["index.html", "tracker.html", "js/autot.js", "js/index.js"]
    for rel in required_files:
        if not (staged_dir / rel).exists():
            return False, tr(lang, "val_tracker_missing_file", file=rel)

    autot_js = (staged_dir / "js" / "autot.js").read_text(encoding="utf-8", errors="replace")
    if TRACKER_AUTOT_HOOK not in autot_js:
        return False, tr(lang, "val_tracker_autot_broken")

    index_js = (staged_dir / "js" / "index.js").read_text(encoding="utf-8", errors="replace")
    if TRACKER_URL_SIGNATURE not in index_js:
        return False, tr(lang, "val_tracker_url_broken")

    tracker_html = (staged_dir / "tracker.html").read_text(encoding="utf-8", errors="replace")
    if "<head>" not in tracker_html:
        return False, tr(lang, "val_tracker_html_broken")

    return True, tr(lang, "val_tracker_ok")


def validate_alttpr_schema_compatibility(
    new_schema: dict[str, Any], lang: str = "en"
) -> dict[str, Any]:
    """Inspect live alttpr.com/randomizer/settings for missing or newly added categories."""
    if not isinstance(new_schema, dict):
        return {
            "compatible": False,
            "missing_keys": sorted(REQUIRED_ALTTPR_SCHEMA_KEYS),
            "new_keys": [],
            "reason": tr(lang, "val_schema_invalid"),
        }

    keys = set(new_schema.keys())
    missing = sorted(REQUIRED_ALTTPR_SCHEMA_KEYS - keys)
    added = sorted(keys - KNOWN_ALTTPR_SCHEMA_KEYS)

    if missing:
        return {
            "compatible": False,
            "missing_keys": missing,
            "new_keys": added,
            "reason": tr(lang, "val_schema_missing", keys=", ".join(missing)),
        }

    return {
        "compatible": True,
        "missing_keys": [],
        "new_keys": added,
        "reason": (
            tr(lang, "val_schema_new_keys", keys=", ".join(added))
            if added
            else tr(lang, "val_schema_ok")
        ),
    }


async def validate_sni_staged_binary(
    staged_dir: Path, temp_root: Path, lang: str = "en"
) -> tuple[bool, str]:
    """Smoke-test a staged SNI binary on ephemeral ports using a real USB2SNES DeviceList query."""
    is_win = sys.platform.startswith("win")
    bin_name = "sni.exe" if is_win else "sni"
    candidates = [p for p in sorted(staged_dir.rglob(bin_name)) if p.is_file()]
    if not candidates:
        return False, tr(lang, "val_sni_missing_bin")

    binary = candidates[0]
    if not is_win:
        binary.chmod(0o755)

    ws_port = _find_free_port()
    grpc_port = _find_free_port()
    grpcweb_port = _find_free_port()
    xdg_dir = temp_root / f"sni_probe_{ws_port}"
    (xdg_dir / "sni").mkdir(parents=True, exist_ok=True)

    env = os.environ.copy()
    env["XDG_CONFIG_HOME"] = str(xdg_dir)
    if is_win:
        env["LOCALAPPDATA"] = str(xdg_dir)
        env["APPDATA"] = str(xdg_dir)
    env["SNI_USB2SNES_LISTEN_ADDRS"] = f"127.0.0.1:{ws_port}"
    env["SNI_GRPC_LISTEN_PORT"] = str(grpc_port)
    env["SNI_GRPCWEB_LISTEN_PORT"] = str(grpcweb_port)
    env["SNI_FXPAKPRO_DISABLE"] = "1"
    env["SNI_RETROARCH_DISABLE"] = "0"

    popen_kwargs: dict[str, Any] = {
        "env": env,
        "stdout": subprocess.DEVNULL,
        "stderr": subprocess.DEVNULL,
        "cwd": str(binary.parent),
    }
    if is_win and hasattr(subprocess, "CREATE_NO_WINDOW"):
        popen_kwargs["creationflags"] = subprocess.CREATE_NO_WINDOW

    proc = subprocess.Popen([str(binary)], **popen_kwargs)
    try:
        for _ in range(15):
            if proc.poll() is not None:
                return False, tr(lang, "val_sni_crashed", code=proc.returncode)
            try:
                async with websockets.connect(
                    f"ws://127.0.0.1:{ws_port}",
                    open_timeout=1.5,
                    close_timeout=1,
                ) as ws:
                    await ws.send(json.dumps({"Opcode": "DeviceList", "Space": "SNES"}))
                    raw = await asyncio.wait_for(ws.recv(), timeout=2)
                    data = json.loads(raw)
                    if "Results" in data:
                        return True, tr(lang, "val_sni_ok")
            except Exception:
                await asyncio.sleep(0.25)
        return False, tr(lang, "val_sni_no_response")
    finally:
        if proc.poll() is None:
            proc.terminate()
            try:
                proc.wait(timeout=3)
            except subprocess.TimeoutExpired:
                proc.kill()
        shutil.rmtree(xdg_dir, ignore_errors=True)


# ---------------------------------------------------------------------------
# GitHub fetch & full staged update orchestrator
# ---------------------------------------------------------------------------


class SafeUpdaterService:
    """Checks and safely applies non-breaking updates for all ALTTPR Deck components."""

    def __init__(
        self,
        paths: AppPaths,
        online_client: AlttprOnlineClient,
        sni_service: SniService,
    ) -> None:
        self.paths = paths
        self.online_client = online_client
        self.sni_service = sni_service

    async def _github_default_branch_head(self, client: httpx.AsyncClient, repo: str) -> dict[str, str]:
        repo_resp = await client.get(f"{GITHUB_API}/repos/{repo}")
        repo_resp.raise_for_status()
        branch = repo_resp.json().get("default_branch", "main")
        commit_resp = await client.get(f"{GITHUB_API}/repos/{repo}/commits/{branch}")
        commit_resp.raise_for_status()
        c = commit_resp.json()
        return {
            "branch": branch,
            "sha": c["sha"],
            "short_sha": c["sha"][:8],
            "date": c.get("commit", {}).get("committer", {}).get("date", ""),
            "message": (c.get("commit", {}).get("message", "") or "").splitlines()[0][:100],
            "zip_url": f"https://github.com/{repo}/archive/refs/heads/{branch}.zip",
        }

    async def _github_latest_sni_release(self, client: httpx.AsyncClient, lang: str = "en") -> dict[str, str]:
        r = await client.get(f"{GITHUB_API}/repos/{SNI_REPO}/releases/latest")
        r.raise_for_status()
        rel = r.json()
        assets = rel.get("assets", [])
        if sys.platform.startswith("win"):
            asset = next(
                (a for a in assets if "windows-amd64" in a["name"] and "notray" in a["name"] and a["name"].endswith(".zip")),
                None,
            ) or next(
                (a for a in assets if "windows-amd64" in a["name"] and a["name"].endswith(".zip")),
                None,
            )
        else:
            asset = next(
                (a for a in assets if "linux-amd64" in a["name"] and "notray" in a["name"] and a["name"].endswith(".tar.xz")),
                None,
            )
        if not asset:
            raise RuntimeError(tr(lang, "val_sni_no_asset"))
        return {
            "tag": rel["tag_name"],
            "date": rel.get("published_at", ""),
            "asset_name": asset["name"],
            "download_url": asset["browser_download_url"],
        }

    async def _download_and_extract_zip(
        self, client: httpx.AsyncClient, zip_url: str, dest_dir: Path
    ) -> Path:
        r = await client.get(zip_url, follow_redirects=True, timeout=90.0)
        r.raise_for_status()
        dest_dir.mkdir(parents=True, exist_ok=True)
        with zipfile.ZipFile(io.BytesIO(r.content)) as zf:
            zf.extractall(dest_dir)
        subdirs = [p for p in dest_dir.iterdir() if p.is_dir()]
        return subdirs[0] if len(subdirs) == 1 else dest_dir

    async def check_updates(self, lang: str = "en") -> dict[str, Any]:
        """Inspect remote versions vs local installed versions without changing anything."""
        installed = load_installed_versions(self.paths)
        results: dict[str, Any] = {}

        headers = {"Accept": "application/vnd.github+json", "User-Agent": "alttpr-deck-updater"}
        async with httpx.AsyncClient(timeout=15.0, headers=headers) as client:
            # 1. alttpr.com schema check
            try:
                r = await client.get(f"{ALTTPR_BASE_URL}/randomizer/settings")
                r.raise_for_status()
                schema = r.json()
                compat = validate_alttpr_schema_compatibility(schema, lang=lang)
                results["alttpr_online"] = {
                    "name": tr(lang, "upd_name_online"),
                    "status": (
                        "blocked_breaking_change"
                        if not compat["compatible"]
                        else ("warning_new_options" if compat["new_keys"] else "ready")
                    ),
                    "compatible": compat["compatible"],
                    "new_keys": compat["new_keys"],
                    "missing_keys": compat["missing_keys"],
                    "message": compat["reason"],
                }
            except Exception as exc:
                results["alttpr_online"] = {
                    "name": tr(lang, "upd_name_online"),
                    "status": "error",
                    "message": tr(lang, "upd_online_connect_err", error=exc),
                }

            # 2. Offline randomizer
            try:
                head = await self._github_default_branch_head(client, OFFLINE_REPO)
                cur_sha = installed.get("offline", {}).get("sha", "")
                up_to_date = bool(cur_sha and cur_sha == head["sha"])
                results["offline"] = {
                    "name": tr(lang, "upd_name_offline"),
                    "status": "up_to_date" if up_to_date else "update_available",
                    "current": cur_sha[:8] if cur_sha else tr(lang, "upd_ver_initial"),
                    "latest": head["short_sha"],
                    "commit_message": head["message"],
                    "date": head["date"],
                }
            except Exception as exc:
                results["offline"] = {
                    "name": tr(lang, "upd_name_offline"),
                    "status": "error",
                    "message": str(exc),
                }

            # 3. Community Tracker
            try:
                head = await self._github_default_branch_head(client, TRACKER_REPO)
                cur_sha = installed.get("tracker", {}).get("sha", "")
                up_to_date = bool(cur_sha and cur_sha == head["sha"])
                results["tracker"] = {
                    "name": tr(lang, "upd_name_tracker"),
                    "status": "up_to_date" if up_to_date else "update_available",
                    "current": cur_sha[:8] if cur_sha else tr(lang, "upd_ver_initial"),
                    "latest": head["short_sha"],
                    "commit_message": head["message"],
                    "date": head["date"],
                }
            except Exception as exc:
                results["tracker"] = {
                    "name": tr(lang, "upd_name_tracker"),
                    "status": "error",
                    "message": str(exc),
                }

            # 4. SNI
            try:
                rel = await self._github_latest_sni_release(client, lang=lang)
                cur_tag = installed.get("sni", {}).get("tag", "")
                if not cur_tag and self.paths.sni_dir.exists():
                    # Infer from folder name e.g. sni-v0.0.103-linux-amd64-notray
                    for child in self.paths.sni_dir.iterdir():
                        if child.is_dir() and child.name.startswith("sni-v"):
                            parts = child.name.split("-")
                            if len(parts) >= 2:
                                cur_tag = parts[1]
                                break
                up_to_date = bool(cur_tag and cur_tag == rel["tag"])
                results["sni"] = {
                    "name": tr(lang, "upd_name_sni"),
                    "status": "up_to_date" if up_to_date else "update_available",
                    "current": cur_tag or tr(lang, "upd_ver_unknown"),
                    "latest": rel["tag"],
                    "date": rel["date"],
                }
            except Exception as exc:
                results["sni"] = {
                    "name": tr(lang, "upd_name_sni"),
                    "status": "error",
                    "message": str(exc),
                }

        return {
            "checked_at": datetime.now(timezone.utc).isoformat(),
            "components": results,
        }

    async def apply_updates(
        self, targets: list[str] | None = None, force: bool = False, lang: str = "en"
    ) -> dict[str, Any]:
        """Download, validate compatibility in staging, and atomically update safe components."""
        wanted = set(targets or ["alttpr_online", "offline", "tracker", "sni"])
        installed = load_installed_versions(self.paths)
        staging_root = self.paths.tmp_dir / f"update_staging_{int(time.time())}"
        staging_root.mkdir(parents=True, exist_ok=True)
        report: dict[str, Any] = {}
        any_blocked = False
        any_warning = False

        headers = {"Accept": "application/vnd.github+json", "User-Agent": "alttpr-deck-updater"}
        try:
            async with httpx.AsyncClient(timeout=30.0, headers=headers) as client:
                # 1. alttpr.com schema & sprites cache
                if "alttpr_online" in wanted:
                    try:
                        r = await client.get(f"{ALTTPR_BASE_URL}/randomizer/settings")
                        r.raise_for_status()
                        schema = r.json()
                        compat = validate_alttpr_schema_compatibility(schema, lang=lang)
                        if not compat["compatible"]:
                            any_blocked = True
                            report["alttpr_online"] = {
                                "name": tr(lang, "upd_name_online"),
                                "status": "blocked_breaking_change",
                                "action_needed": True,
                                "message": tr(lang, "upd_online_blocked", reason=compat["reason"]),
                            }
                        else:
                            await self.online_client.get_schema(force_refresh=True)
                            sprites = await self.online_client.get_sprites(force_refresh=True)
                            installed["alttpr_online"] = {
                                "updated_at": datetime.now(timezone.utc).isoformat(),
                                "sprites_count": len(sprites),
                            }
                            if compat["new_keys"]:
                                any_warning = True
                                report["alttpr_online"] = {
                                    "name": tr(lang, "upd_name_online"),
                                    "status": "updated_with_warning",
                                    "action_needed": True,
                                    "message": tr(
                                        lang,
                                        "upd_online_warn",
                                        count=len(sprites),
                                        keys=", ".join(compat["new_keys"]),
                                    ),
                                }
                            else:
                                report["alttpr_online"] = {
                                    "name": tr(lang, "upd_name_online"),
                                    "status": "updated",
                                    "action_needed": False,
                                    "message": tr(lang, "upd_online_ok", count=len(sprites)),
                                }
                    except Exception as exc:
                        report["alttpr_online"] = {
                            "name": tr(lang, "upd_name_online"),
                            "status": "error",
                            "action_needed": False,
                            "message": tr(lang, "upd_conn_err", error=exc),
                        }

                # 2. Offline ALttPDoorRandomizer
                if "offline" in wanted:
                    try:
                        head = await self._github_default_branch_head(client, OFFLINE_REPO)
                        cur_sha = installed.get("offline", {}).get("sha", "")
                        if not force and cur_sha == head["sha"] and self.paths.offline_dir.exists():
                            report["offline"] = {
                                "name": tr(lang, "upd_name_offline"),
                                "status": "up_to_date",
                                "action_needed": False,
                                "message": tr(lang, "upd_already_latest", version=head["short_sha"]),
                            }
                        else:
                            staged = await self._download_and_extract_zip(
                                client, head["zip_url"], staging_root / "offline"
                            )
                            ok, reason = validate_offline_staged_dir(staged, lang=lang)
                            if not ok:
                                any_blocked = True
                                report["offline"] = {
                                    "name": tr(lang, "upd_name_offline"),
                                    "status": "blocked_breaking_change",
                                    "action_needed": True,
                                    "message": tr(
                                        lang,
                                        "upd_offline_blocked",
                                        version=head["short_sha"],
                                        reason=reason,
                                    ),
                                }
                            else:
                                _atomic_replace_dir(staged, self.paths.offline_dir)
                                installed["offline"] = {
                                    "sha": head["sha"],
                                    "short_sha": head["short_sha"],
                                    "updated_at": datetime.now(timezone.utc).isoformat(),
                                }
                                report["offline"] = {
                                    "name": tr(lang, "upd_name_offline"),
                                    "status": "updated",
                                    "action_needed": False,
                                    "message": tr(
                                        lang,
                                        "upd_offline_ok",
                                        version=head["short_sha"],
                                        commit_msg=head["message"],
                                        reason=reason,
                                    ),
                                }
                    except Exception as exc:
                        report["offline"] = {
                            "name": tr(lang, "upd_name_offline"),
                            "status": "error",
                            "action_needed": False,
                            "message": tr(lang, "upd_offline_err", error=exc),
                        }

                # 3. ALTTPR Community Tracker (Dunka)
                if "tracker" in wanted:
                    try:
                        head = await self._github_default_branch_head(client, TRACKER_REPO)
                        cur_sha = installed.get("tracker", {}).get("sha", "")
                        if not force and cur_sha == head["sha"] and self.paths.tracker_dir.exists():
                            report["tracker"] = {
                                "name": tr(lang, "upd_name_tracker"),
                                "status": "up_to_date",
                                "action_needed": False,
                                "message": tr(lang, "upd_already_latest", version=head["short_sha"]),
                            }
                        else:
                            staged = await self._download_and_extract_zip(
                                client, head["zip_url"], staging_root / "tracker"
                            )
                            # Strip large redundant tracker.zip if present
                            (staged / "tracker.zip").unlink(missing_ok=True)
                            ok, reason = validate_tracker_staged_dir(staged, lang=lang)
                            if not ok:
                                any_blocked = True
                                report["tracker"] = {
                                    "name": tr(lang, "upd_name_tracker"),
                                    "status": "blocked_breaking_change",
                                    "action_needed": True,
                                    "message": tr(
                                        lang,
                                        "upd_tracker_blocked",
                                        version=head["short_sha"],
                                        reason=reason,
                                    ),
                                }
                            else:
                                _atomic_replace_dir(staged, self.paths.tracker_dir)
                                installed["tracker"] = {
                                    "sha": head["sha"],
                                    "short_sha": head["short_sha"],
                                    "updated_at": datetime.now(timezone.utc).isoformat(),
                                }
                                report["tracker"] = {
                                    "name": tr(lang, "upd_name_tracker"),
                                    "status": "updated",
                                    "action_needed": False,
                                    "message": tr(
                                        lang,
                                        "upd_tracker_ok",
                                        version=head["short_sha"],
                                        commit_msg=head["message"],
                                        reason=reason,
                                    ),
                                }
                    except Exception as exc:
                        report["tracker"] = {
                            "name": tr(lang, "upd_name_tracker"),
                            "status": "error",
                            "action_needed": False,
                            "message": tr(lang, "upd_tracker_err", error=exc),
                        }

                # 4. SNI
                if "sni" in wanted:
                    try:
                        rel = await self._github_latest_sni_release(client, lang=lang)
                        cur_tag = installed.get("sni", {}).get("tag", "")
                        if not cur_tag and self.paths.sni_dir.exists():
                            for child in self.paths.sni_dir.iterdir():
                                if child.is_dir() and child.name.startswith("sni-v"):
                                    parts = child.name.split("-")
                                    if len(parts) >= 2:
                                        cur_tag = parts[1]
                                        break
                        if not force and cur_tag == rel["tag"] and self.paths.sni_dir.exists():
                            report["sni"] = {
                                "name": tr(lang, "upd_name_sni"),
                                "status": "up_to_date",
                                "action_needed": False,
                                "message": tr(lang, "upd_already_latest", version=rel["tag"]),
                            }
                        else:
                            dl = await client.get(rel["download_url"], follow_redirects=True, timeout=90.0)
                            dl.raise_for_status()
                            staged_sni = staging_root / "sni"
                            staged_sni.mkdir(parents=True, exist_ok=True)
                            if rel["asset_name"].endswith(".zip"):
                                with zipfile.ZipFile(io.BytesIO(dl.content)) as zf:
                                    zf.extractall(staged_sni)
                            else:
                                with tarfile.open(fileobj=io.BytesIO(dl.content), mode="r:xz") as tf:
                                    tf.extractall(staged_sni)

                            ok, reason = await validate_sni_staged_binary(staged_sni, staging_root, lang=lang)
                            if not ok:
                                any_blocked = True
                                report["sni"] = {
                                    "name": tr(lang, "upd_name_sni"),
                                    "status": "blocked_breaking_change",
                                    "action_needed": True,
                                    "message": tr(
                                        lang,
                                        "upd_sni_blocked",
                                        version=rel["tag"],
                                        reason=reason,
                                    ),
                                }
                            else:
                                was_running = self.sni_service.is_running()
                                if was_running:
                                    self.sni_service.stop()
                                _atomic_replace_dir(staged_sni, self.paths.sni_dir)
                                if was_running:
                                    self.sni_service.start(load_app_settings(self.paths))
                                installed["sni"] = {
                                    "tag": rel["tag"],
                                    "updated_at": datetime.now(timezone.utc).isoformat(),
                                }
                                report["sni"] = {
                                    "name": tr(lang, "upd_name_sni"),
                                    "status": "updated",
                                    "action_needed": False,
                                    "message": tr(
                                        lang,
                                        "upd_sni_ok",
                                        version=rel["tag"],
                                        reason=reason,
                                    ),
                                }
                    except Exception as exc:
                        report["sni"] = {
                            "name": tr(lang, "upd_name_sni"),
                            "status": "error",
                            "action_needed": False,
                            "message": tr(lang, "upd_sni_err", error=exc),
                        }

            save_installed_versions(self.paths, installed)
        finally:
            shutil.rmtree(staging_root, ignore_errors=True)

        return {
            "completed_at": datetime.now(timezone.utc).isoformat(),
            "any_blocked": any_blocked,
            "any_warning": any_warning,
            "components": report,
        }
