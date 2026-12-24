"""Unit and integration tests for ALTTPR Deck backend."""

from __future__ import annotations

import hashlib
import random
from pathlib import Path

from fastapi.testclient import TestClient

from backend.alttpr_offline import build_offline_cli_args
from backend.alttpr_online import (
    CustomizerConfig,
    OnlineSeedOptions,
    build_alttpr_api_payload,
    derive_tracker_params,
    extract_hash_from_input,
)
from backend.app import GenerateRequest, create_app
from backend.config import (
    AppPaths,
    CosmeticFavorites,
    CosmeticsConfig,
    CosmeticsRandomizeConfig,
    VANILLA_JP10_SIZE,
    resolve_cosmetics,
)
from backend.rom_manager import inspect_rom_file
from backend.tracker_service import (
    build_dunka_tracker_query,
    get_patched_autot_js,
    render_qr_svg,
    resolve_dunka_sprite,
)
from backend.updater_service import (
    validate_alttpr_schema_compatibility,
    validate_offline_staged_dir,
    validate_sni_staged_binary,
    validate_tracker_staged_dir,
)


def test_build_alttpr_api_payload_full_options():
    opts = OnlineSeedOptions(
        glitches="overworld_glitches",
        item_placement="advanced",
        dungeon_items="full",
        accessibility="locations",
        goal="fast_ganon",
        tower_open="5",
        ganon_open="6",
        world_state="inverted",
        entrance_shuffle="crossed",
        boss_shuffle="random",
        enemy_shuffle="shuffled",
        enemy_damage="shuffled",
        enemy_health="hard",
        pot_shuffle="on",
        hints="off",
        weapons="swordless",
        item_pool="hard",
        item_functionality="expert",
        spoilers="on",
        tournament=False,
        allow_quickswap=True,
        pseudoboots=True,
    )
    payload, endpoint = build_alttpr_api_payload(opts)
    assert endpoint == "/api/randomizer"
    assert payload["glitches"] == "overworld_glitches"
    assert payload["dungeon_items"] == "full"
    assert payload["crystals"] == {"ganon": "6", "tower": "5"}
    assert payload["mode"] == "inverted"
    assert payload["entrances"] == "crossed"
    assert payload["enemizer"]["boss_shuffle"] == "random"
    assert payload["enemizer"]["pot_shuffle"] == "on"
    assert payload["item"] == {"pool": "hard", "functionality": "expert"}
    assert payload["allow_quickswap"] is True
    assert payload["pseudoboots"] is True


def test_extract_hash_from_url_and_raw():
    assert extract_hash_from_input("https://alttpr.com/en/h/7mG5q1P2yO") == "7mG5q1P2yO"
    assert extract_hash_from_input("  7mG5q1P2yO ") == "7mG5q1P2yO"


def test_offline_cli_args_translation():
    opts = OnlineSeedOptions(
        world_state="inverted",
        dungeon_items="full",
        goal="fast_ganon",
        tower_open="4",
        ganon_open="5",
        weapons="swordless",
        entrance_shuffle="crossed",
        boss_shuffle="random",
        enemy_shuffle="shuffled",
        pot_shuffle="on",
        cosmetics=CosmeticsConfig(
            heart_color="blue",
            heart_speed="off",
            menu_speed="instant",
            quickswap=True,
            music=False,
            reduce_flashing=True,
        ),
    )
    args = build_offline_cli_args(
        opts=opts,
        clean_base_rom=Path("/tmp/base.sfc"),
        output_dir=Path("/tmp/out"),
        output_name="test_seed",
        door_shuffle="basic",
    )
    assert "--create_rom" in args
    assert "--mode" in args and "inverted" in args
    assert "--door_shuffle" in args and "basic" in args
    assert "--mapshuffle" in args
    assert "--compassshuffle" in args
    assert "--keyshuffle" in args and "wild" in args
    assert "--bigkeyshuffle" in args
    assert "--quickswap" in args
    assert "--disablemusic" in args
    assert "--reduce_flashing" in args
    assert "--heartcolor" in args and "blue" in args


def test_dunka_tracker_query_encoding():
    q = build_dunka_tracker_query(
        {
            "world_state": "inverted",
            "dungeon_items": "full",
            "entrance_shuffle": "crossed",
            "goal": "fast_ganon",
            "tower_open": "5",
            "ganon_open": "6",
            "weapons": "swordless",
            "boss_shuffle": "random",
            "enemy_shuffle": "shuffled",
            "glitches": "none",
        },
        ws_port=23074,
        map_layout="V",
    )
    assert "f=ISNNSSNN1111NNNNFC5C6S" in q
    assert "&d=VNNN000000N0" in q
    assert "&a=Y23074" in q


def test_qr_svg_renders():
    svg = render_qr_svg("http://192.168.1.50:8765/tracker/tracker.html?f=test")
    assert "<svg" in svg
    assert "</svg>" in svg


def test_patched_autot_js_uses_window_hostname():
    paths = AppPaths()
    if (paths.tracker_dir / "js" / "autot.js").exists():
        js = get_patched_autot_js(paths)
        assert "/ws/sni" in js
        assert "window.location.host" in js
        assert 'host="ws://localhost:"' not in js
        assert "__alttprLiveSram" in js
        assert "__alttprBombCount" in js
        assert "__alttprGameMode" in js
        assert "0x007FC0" not in js
        assert "0x040C" in js
        assert "0x00A0" in js
        assert "__alttprCurrentRoom" in js
        assert "__alttprOnSramUpdate" in js


def test_rom_validation_rejects_bad_size_and_md5(tmp_path: Path):
    bad = tmp_path / "wrong.sfc"
    bad.write_bytes(b"\x00" * 1024)
    res = inspect_rom_file(bad)
    assert res["valid"] is False
    assert "unexpected_size" in res["reason"]

    wrong_md5 = tmp_path / "wrong_md5.sfc"
    wrong_md5.write_bytes(b"\x00" * VANILLA_JP10_SIZE)
    res2 = inspect_rom_file(wrong_md5)
    assert res2["valid"] is False
    assert res2["md5"] == hashlib.md5(b"\x00" * VANILLA_JP10_SIZE).hexdigest()


def test_fastapi_endpoints(tmp_path: Path):
    app = create_app(data_dir=tmp_path / "data")
    client = TestClient(app)

    r_schema = client.get("/api/schema")
    assert r_schema.status_code == 200
    body = r_schema.json()
    assert "goals" in body["schema"]
    assert "open_standard" in body["community_presets"]

    r_tracker = client.get("/api/tracker/info?layout=V")
    assert r_tracker.status_code == 200
    tbody = r_tracker.json()
    assert "<svg" in tbody["qr_svg"]
    assert tbody["selected_url"].endswith("/m")
    assert tbody["urls"]["short_desktop_url"].endswith("/pc")

    r_short_pc = client.get("/pc", follow_redirects=False)
    assert r_short_pc.status_code == 302
    assert "/tracker/tracker.html?" in r_short_pc.headers["location"]
    assert "&d=M" in r_short_pc.headers["location"]
    assert "&p=link" in r_short_pc.headers["location"]

    r_short_m = client.get("/m", follow_redirects=False)
    assert r_short_m.status_code == 302
    assert "&d=V" in r_short_m.headers["location"]
    assert "&p=link" in r_short_m.headers["location"]

    r_autot = client.get("/tracker/js/autot.js")
    assert r_autot.status_code == 200
    assert "/ws/sni" in r_autot.text
    assert "window.location.host" in r_autot.text

    r_qr = client.get("/api/tracker/qr.svg?layout=V")
    assert r_qr.status_code == 200
    assert "image/svg+xml" in r_qr.headers["content-type"]

    r_preset = client.post(
        "/api/presets",
        json={"name": "Mi Torneo", "description": "Open 5/5", "settings": {"goal": "fast_ganon"}},
    )
    assert r_preset.status_code == 200
    assert any(p["name"] == "Mi Torneo" for p in r_preset.json()["user_presets"])

    r_ui = client.get("/")
    assert r_ui.status_code == 200
    assert "ALTTPR DECK" in r_ui.text

    r_tracker_html = client.get("/tracker/tracker.html")
    assert r_tracker_html.status_code == 200
    assert "viewport" in r_tracker_html.text
    assert "alttpr-awake-btn" in r_tracker_html.text
    assert "alttpr-tag-mode-btn" in r_tracker_html.text
    assert "alttpr-tag-modal" in r_tracker_html.text
    assert "alttpr-boss-modal" in r_tracker_html.text
    assert "alttpr-room-zoom-backdrop" in r_tracker_html.text
    assert "alttpr-dun-btn" in r_tracker_html.text
    assert "alttpr-dun-panel" in r_tracker_html.text
    assert "alttpr-emo.css" in r_tracker_html.text
    assert "alttpr-emo.js" in r_tracker_html.text
    assert "Eastern Palace" in r_tracker_html.text

    r_emo_css = client.get("/tracker/alttpr-emo.css")
    assert r_emo_css.status_code == 200
    assert "alttpr-map-tag-wrap" in r_emo_css.text
    assert "alttpr-need-bombs" in r_emo_css.text
    assert "alttpr-emo-locked" in r_emo_css.text
    assert "alttpr-boss-unk-ring" in r_emo_css.text
    assert "eg1.png" in r_emo_css.text

    r_emo_js = client.get("/tracker/alttpr-emo.js")
    assert r_emo_js.status_code == 200
    assert "images/items/flute.png" in r_emo_js.text
    assert "computeLiveSramDungeonReachable" in r_emo_js.text
    assert "applyBombNeedHighlights" in r_emo_js.text
    assert "bindRomStateKey" in r_emo_js.text
    assert "/api/tracker/state" in r_emo_js.text

    # Persistent tracker state API (save -> reload -> delete)
    assert client.get("/api/tracker/state?key=test_seed").json()["state"] is None
    sample_state = {"chestTags": {"38": "Cane of Byrna"}, "enemizer": [0, 8, 10], "chestOpened": [1, 2]}
    r_save = client.put("/api/tracker/state?key=test_seed", json={"state": sample_state})
    assert r_save.status_code == 200 and r_save.json()["ok"] is True
    r_load = client.get("/api/tracker/state?key=test_seed")
    assert r_load.status_code == 200
    assert r_load.json()["state"]["chestTags"]["38"] == "Cane of Byrna"
    assert r_load.json()["state"]["enemizer"] == [0, 8, 10]
    r_del = client.delete("/api/tracker/state?key=test_seed")
    assert r_del.status_code == 200 and r_del.json()["removed"] is True
    assert client.get("/api/tracker/state?key=test_seed").json()["state"] is None

    r_mp4 = client.get("/keepawake.mp4")
    assert r_mp4.status_code == 200
    assert len(r_mp4.content) > 500

    # Dunka tracker sprite name resolution
    paths_real = AppPaths()
    assert resolve_dunka_sprite(paths_real, "Link") == "link"
    assert resolve_dunka_sprite(paths_real, "Adventure 2600") == "adventure_2600"
    assert resolve_dunka_sprite(paths_real, "SpriteInventadoQueNoExiste") == "link"

    # Help dictionary covers all main options
    help_map = body["help"]
    for key in (
        "world_state",
        "glitches",
        "item_placement",
        "accessibility",
        "goal",
        "dungeon_items",
        "entrance_shuffle",
        "__door_shuffle",
        "weapons",
        "item_pool",
        "item_functionality",
        "boss_shuffle",
        "enemy_shuffle",
        "pot_shuffle",
        "cosmetic_heart_color",
    ):
        assert key in help_map and help_map[key]["summary"]

    # Progress endpoint
    r_prog = client.get("/api/generate/progress")
    assert r_prog.status_code == 200
    assert r_prog.json()["running"] is False

    # Lightweight launch status endpoint (does not probe SNI)
    r_lstat = client.get("/api/launch/status")
    assert r_lstat.status_code == 200
    assert r_lstat.json()["game_running"] is False

    # Settings persistence for favorite cosmetics and random modes
    s_cur = client.get("/api/settings").json()
    s_cur["cosmetic_favorites"]["sprites"] = ["Link", "Samus", "Zelda"]
    s_cur["cosmetics_random"]["sprite_mode"] = "favorites"
    r_put = client.put("/api/settings", json=s_cur)
    assert r_put.status_code == 200
    assert client.get("/api/settings").json()["cosmetic_favorites"]["sprites"] == ["Link", "Samus", "Zelda"]


def test_resolve_cosmetics_favorites_and_all():
    base = CosmeticsConfig(sprite="Link", heart_color="red", heart_speed="half", menu_speed="normal")
    favs = CosmeticFavorites(
        sprites=["Samus", "Zelda"],
        heart_colors=["blue", "green"],
        heart_speeds=["off", "quarter"],
        menu_speeds=["instant", "fast"],
    )
    rand_fav = CosmeticsRandomizeConfig(
        sprite_mode="favorites",
        heart_color_mode="favorites",
        heart_speed_mode="favorites",
        menu_speed_mode="favorites",
    )
    rng = random.Random(42)
    rolled = [resolve_cosmetics(base, rand_fav, favs, rng=rng) for _ in range(12)]
    assert all(c.sprite in ("Samus", "Zelda") for c in rolled)
    assert all(c.heart_color in ("blue", "green") for c in rolled)
    assert all(c.heart_speed in ("off", "quarter") for c in rolled)
    assert all(c.menu_speed in ("instant", "fast") for c in rolled)
    assert len({c.sprite for c in rolled}) == 2

    rand_all = CosmeticsRandomizeConfig(sprite_mode="all", heart_color_mode="all")
    rolled_all = [
        resolve_cosmetics(base, rand_all, favs, all_sprite_names=["Mario", "Kirby", "Frog"], rng=rng)
        for _ in range(12)
    ]
    assert all(c.sprite in ("Mario", "Kirby", "Frog") for c in rolled_all)


def test_batch_count_validation():
    req = GenerateRequest(count=5)
    assert req.count == 5
    try:
        GenerateRequest(count=0)
        assert False, "count=0 should fail validation"
    except Exception:
        pass
    try:
        GenerateRequest(count=25)
        assert False, "count=25 should fail validation"
    except Exception:
        pass


def test_safe_updater_offline_validator(tmp_path: Path):
    paths = AppPaths()
    ok, msg = validate_offline_staged_dir(paths.offline_dir)
    assert ok is True, msg

    # Breaking case 1: script exits with error (e.g. new missing dependency)
    broken_dep = tmp_path / "broken_dep"
    broken_dep.mkdir()
    (broken_dep / "DungeonRandomizer.py").write_text("import nonexistent_pkg_xyz\n", encoding="utf-8")
    ok_dep, msg_dep = validate_offline_staged_dir(broken_dep)
    assert ok_dep is False
    assert "failed to start" in msg_dep.lower()

    ok_dep_es, msg_dep_es = validate_offline_staged_dir(broken_dep, lang="es")
    assert ok_dep_es is False
    assert "no arrancó" in msg_dep_es.lower()

    # Breaking case 2: CLI flag removed/renamed
    broken_cli = tmp_path / "broken_cli"
    broken_cli.mkdir()
    (broken_cli / "DungeonRandomizer.py").write_text("print('usage: --rom --mode')\n", encoding="utf-8")
    ok_cli, msg_cli = validate_offline_staged_dir(broken_cli)
    assert ok_cli is False
    assert "--door_shuffle" in msg_cli


def test_safe_updater_tracker_validator(tmp_path: Path):
    paths = AppPaths()
    ok, msg = validate_tracker_staged_dir(paths.tracker_dir)
    assert ok is True, msg

    # Breaking case: autot.js WebSocket hook changed
    bad_tracker = tmp_path / "bad_tracker"
    (bad_tracker / "js").mkdir(parents=True)
    (bad_tracker / "index.html").write_text("<html><head></head></html>", encoding="utf-8")
    (bad_tracker / "tracker.html").write_text("<html><head></head></html>", encoding="utf-8")
    (bad_tracker / "js" / "autot.js").write_text("function connect() { new WebSocket('ws://changed'); }", encoding="utf-8")
    (bad_tracker / "js" / "index.js").write_text("tracker.html?f=changed", encoding="utf-8")
    ok_bad, msg_bad = validate_tracker_staged_dir(bad_tracker)
    assert ok_bad is False
    assert "autot.js" in msg_bad


def test_safe_updater_schema_validator():
    paths = AppPaths()
    import json
    base_schema = json.loads((paths.project_root / "backend" / "alttpr_schema_fallback.json").read_text(encoding="utf-8"))

    res_ok = validate_alttpr_schema_compatibility(base_schema)
    assert res_ok["compatible"] is True
    assert res_ok["new_keys"] == []

    # Added new top-level category -> compatible with warning
    with_new = {**base_schema, "new_awesome_mode": {"a": "A"}}
    res_new = validate_alttpr_schema_compatibility(with_new)
    assert res_new["compatible"] is True
    assert res_new["new_keys"] == ["new_awesome_mode"]

    # Missing required category -> blocked
    broken = dict(base_schema)
    broken.pop("goals")
    res_bad = validate_alttpr_schema_compatibility(broken)
    assert res_bad["compatible"] is False
    assert "goals" in res_bad["missing_keys"]


def test_safe_updater_sni_smoke_probe(tmp_path: Path):
    import asyncio
    paths = AppPaths()
    ok, msg = asyncio.run(validate_sni_staged_binary(paths.sni_dir, tmp_path))
    assert ok is True, msg

    empty_dir = tmp_path / "empty_sni"
    empty_dir.mkdir()
    ok_empty, _ = asyncio.run(validate_sni_staged_binary(empty_dir, tmp_path))
    assert ok_empty is False


def test_native_customizer_online_and_offline_payload():
    opts = OnlineSeedOptions(
        world_state="open",
        goal="triforce-hunt",
        customizer=CustomizerConfig(
            enabled=True,
            custom_settings={
                "item.Goal.Required": "25",
                "rom.timerMode": "countdown-ohko",
                "rom.genericKeys": True,
                "rom.rupeeBow": True,
            },
            custom_glitches={"canBootsClip": True, "canWaterWalk": True},
            starting_equipment={
                "BossHeartContainer": 5,
                "PegasusBoots": 1,
                "ProgressiveGlove": 2,
                "Bottle1": 7,
            },
            item_pool_overrides={"TriforcePiece": 40, "ProgressiveSword": 6},
        ),
    )
    payload, endpoint = build_alttpr_api_payload(opts)
    assert endpoint == "/api/customizer"
    assert payload["custom"]["item.Goal.Required"] == "25"
    assert payload["custom"]["rom.timerMode"] == "countdown-ohko"
    assert payload["custom"]["rom.genericKeys"] is True
    assert payload["custom"]["canBootsClip"] is True
    assert payload["custom"]["canWaterWalk"] is True
    assert payload["custom"]["item"]["count"]["TriforcePiece"] == 40
    assert payload["custom"]["item"]["count"]["ProgressiveSword"] == 6
    assert payload["eq"].count("BossHeartContainer") == 5
    assert "PegasusBoots" in payload["eq"]
    assert "BottleWithFairy" in payload["eq"]

    cli_args = build_offline_cli_args(
        opts=opts,
        clean_base_rom=Path("/tmp/base.sfc"),
        output_dir=Path("/tmp/out"),
        output_name="cust_off",
    )
    assert "--usestartinventory" in cli_args
    assert "--startinventory" in cli_args
    idx = cli_args.index("--startinventory")
    assert "Pegasus Boots" in cli_args[idx + 1]
    assert "Progressive Glove" in cli_args[idx + 1]


def test_ws_sni_proxy_live_roundtrip(tmp_path: Path):
    """Verify FastAPI /ws/sni proxies USB2SNES DeviceList cleanly to real local SNI."""
    app = create_app(data_dir=tmp_path / "ws_data")
    with TestClient(app) as client:
        with client.websocket_connect("/ws/sni") as ws:
            ws.send_text('{"Opcode":"DeviceList","Space":"SNES"}')
            reply = ws.receive_json()
            assert "Results" in reply
            assert isinstance(reply["Results"], list)


def test_steam_artwork_vdf_installer(tmp_path: Path):
    """Verify binary shortcuts.vdf parsing and automatic Steam grid artwork installation."""
    import importlib.util
    import struct

    script_path = AppPaths().project_root / "scripts" / "install-steam-artwork.py"
    spec = importlib.util.spec_from_file_location("install_steam_artwork", script_path)
    assert spec and spec.loader
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)

    signed_appid = -123456789
    expected_unsigned = signed_appid & 0xFFFFFFFF

    vdf_bytes = (
        b"\x00shortcuts\x00"
        b"\x000\x00"
        b"\x02appid\x00" + struct.pack("<i", signed_appid) +
        b"\x01AppName\x00ALTTPR Deck\x00"
        b"\x01Exe\x00\"/home/deck/alttpr-deck/scripts/launch-alttpr-deck.sh\"\x00"
        b"\x08"
        b"\x08"
        b"\x08"
    )

    fake_home = tmp_path / "home"
    cfg_dir = fake_home / ".local" / "share" / "Steam" / "userdata" / "12345678" / "config"
    cfg_dir.mkdir(parents=True)
    (cfg_dir / "shortcuts.vdf").write_bytes(vdf_bytes)

    artwork_dir = AppPaths().project_root / "assets" / "steam"
    summary = mod.install_artwork_to_steam(artwork_dir, home_dir=fake_home)
    assert len(summary) == 1
    assert str(expected_unsigned) in summary[0]

    grid_dir = cfg_dir / "grid"
    for suffix in ("p.png", ".png", "_hero.png", "_logo.png", "_icon.png"):
        f = grid_dir / f"{expected_unsigned}{suffix}"
        assert f.exists() and f.stat().st_size > 10_000


def test_i18n_default_english_and_persisted_language_switch(tmp_path: Path):
    """Default language is English, and selecting Spanish persists across app restarts."""
    data_dir = tmp_path / "i18n_data"
    app1 = create_app(data_dir=data_dir)
    client1 = TestClient(app1)

    # Default settings -> English
    settings = client1.get("/api/settings").json()
    assert settings["ui_language"] == "en"

    schema_en = client1.get("/api/schema").json()
    assert schema_en["lang"] == "en"
    assert schema_en["community_presets"]["open_standard"]["label"] == "Open (Classic)"
    assert schema_en["help"]["world_state"]["title"] == "World State"
    assert "Within each dungeon" in schema_en["offline_door_shuffle"]["basic"]

    tracker_en = client1.get("/tracker/tracker.html")
    assert tracker_en.status_code == 200
    assert "Keep screen on" in tracker_en.text

    # Switch to Spanish and persist
    settings["ui_language"] = "es"
    r_put = client1.put("/api/settings", json=settings)
    assert r_put.status_code == 200
    assert r_put.json()["ui_language"] == "es"

    # Simulate a fresh app restart using the same data_dir
    app2 = create_app(data_dir=data_dir)
    client2 = TestClient(app2)
    assert client2.get("/api/settings").json()["ui_language"] == "es"

    schema_es = client2.get("/api/schema").json()
    assert schema_es["lang"] == "es"
    assert schema_es["community_presets"]["open_standard"]["label"] == "Open (Clásico)"
    assert schema_es["help"]["world_state"]["title"] == "Estado del Mundo (World State)"
    assert "Dentro de cada mazmorra" in schema_es["offline_door_shuffle"]["basic"]

    tracker_es = client2.get("/tracker/tracker.html")
    assert tracker_es.status_code == 200
    assert "Mantener pantalla" in tracker_es.text
    assert "Palacio del Este" in tracker_es.text
    assert "Mazmorras" in tracker_es.text

    # Explicit query override still works
    assert client2.get("/api/schema?lang=en").json()["help"]["goal"]["title"] == "Goal"


def test_i18n_key_parity_across_backend_and_frontend():
    """Verify EN/ES key parity in backend i18n, options_help, and frontend i18n/HTML/JS."""
    import re
    from backend.alttpr_online import COMMUNITY_PRESETS, COMMUNITY_PRESETS_ES
    from backend.i18n import MESSAGES
    from backend.options_help import OPTIONS_HELP_EN, OPTIONS_HELP_ES

    assert set(MESSAGES["en"].keys()) == set(MESSAGES["es"].keys())
    assert set(OPTIONS_HELP_EN.keys()) == set(OPTIONS_HELP_ES.keys())
    assert set(COMMUNITY_PRESETS.keys()) == set(COMMUNITY_PRESETS_ES.keys())

    root = AppPaths().project_root
    i18n_js = (root / "frontend" / "i18n.js").read_text(encoding="utf-8")
    en_block = i18n_js.split("    en: {", 1)[1].split("    },\n    es: {", 1)[0]
    es_block = i18n_js.split("    es: {", 1)[1].split("    },\n  };", 1)[0]
    en_keys = set(re.findall(r'"([a-z0-9_.-]+)":', en_block))
    es_keys = set(re.findall(r'"([a-z0-9_.-]+)":', es_block))
    assert en_keys == es_keys
    assert len(en_keys) > 200

    # Every key referenced in index.html or app.js must exist in frontend/i18n.js
    html = (root / "frontend" / "index.html").read_text(encoding="utf-8")
    app_js = (root / "frontend" / "app.js").read_text(encoding="utf-8")
    html_keys = set(re.findall(r'data-i18n(?:-[a-z]+)?="([a-z0-9_.-]+)"', html))
    js_keys = set(re.findall(r'\bt\("([a-z0-9_.-]+)"', app_js))
    missing_html = html_keys - en_keys
    missing_js = js_keys - en_keys
    assert not missing_html, f"Missing HTML i18n keys: {missing_html}"
    assert not missing_js, f"Missing JS i18n keys: {missing_js}"


def test_bootstrap_vendor_helpers(tmp_path: Path):
    """Verify bootstrap-vendor.py reads pinned Electron version and preserves zip modes/symlinks."""
    import importlib.util
    import io
    import stat
    import zipfile

    script_path = AppPaths().project_root / "scripts" / "bootstrap-vendor.py"
    spec = importlib.util.spec_from_file_location("bootstrap_vendor", script_path)
    assert spec and spec.loader
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)

    ver = mod.read_pinned_electron_version(AppPaths().project_root)
    assert ver and ver.count(".") == 2

    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w") as zf:
        zi = zipfile.ZipInfo("bin/tool")
        zi.external_attr = (stat.S_IFREG | 0o755) << 16
        zf.writestr(zi, b"#!/bin/sh\necho ok\n")
    out_dir = tmp_path / "extracted"
    mod._extract_zip_preserving_mode(buf.getvalue(), out_dir)
    extracted = out_dir / "bin" / "tool"
    assert extracted.exists()
    assert extracted.stat().st_mode & 0o111

    # Cross-platform asset selection (Linux & Windows)
    sample_assets = [
        {"name": "sni-v0.0.103-linux-amd64-notray.tar.xz", "browser_download_url": "https://example/linux.tar.xz"},
        {"name": "sni-v0.0.103-windows-amd64.zip", "browser_download_url": "https://example/win.zip"},
    ]
    assert mod.select_sni_asset(sample_assets, windows=False)["name"].endswith("linux-amd64-notray.tar.xz")
    assert mod.select_sni_asset(sample_assets, windows=True)["name"].endswith("windows-amd64.zip")

    core_lin, url_lin = mod.get_snes_core_target(windows=False)
    core_win, url_win = mod.get_snes_core_target(windows=True)
    assert core_lin.endswith(".so") and "/linux/" in url_lin
    assert core_win.endswith(".dll") and "/windows/" in url_win

    elec_lin, eurl_lin = mod.get_electron_download_target("35.7.5", windows=False)
    elec_win, eurl_win = mod.get_electron_download_target("35.7.5", windows=True)
    assert elec_lin == "electron" and "linux-x64.zip" in eurl_lin
    assert elec_win == "electron.exe" and "win32-x64.zip" in eurl_win


def test_windows_platform_discovery(tmp_path: Path, monkeypatch):
    """Verify SNI binary and RetroArch .dll core discovery on simulated Windows."""
    import sys
    from backend import retroarch_launcher, sni_service
    from backend.config import AppSettings

    monkeypatch.setattr(sys, "platform", "win32")

    paths = AppPaths(data_dir=tmp_path / "data")
    paths.vendor_dir = tmp_path / "vendor"
    paths.sni_dir = paths.vendor_dir / "sni"
    (paths.sni_dir / "sni-win").mkdir(parents=True)
    sni_exe = paths.sni_dir / "sni-win" / "sni.exe"
    sni_exe.write_bytes(b"MZ")
    assert sni_service.find_sni_binary(paths) == sni_exe

    cores_dir = paths.vendor_dir / "cores"
    cores_dir.mkdir(parents=True)
    dll_core = cores_dir / "bsnes_mercury_balanced_libretro.dll"
    dll_core.write_bytes(b"MZ")

    fake_ra = tmp_path / "RetroArch-Win64" / "retroarch.exe"
    fake_ra.parent.mkdir(parents=True)
    fake_ra.write_bytes(b"MZ")
    monkeypatch.setattr(retroarch_launcher, "_find_native_retroarch", lambda: str(fake_ra))

    settings = AppSettings(retroarch_mode="flatpak")
    env = retroarch_launcher.detect_retroarch_environment(settings, paths=paths)
    assert env["mode"] == "native"
    assert env["selected_core"] == str(dll_core)
    assert any(c["name"].endswith(".dll") for c in env["available_cores"])

    cfg_path = retroarch_launcher.write_network_append_config(paths, udp_port=55355)
    cfg_text = cfg_path.read_text(encoding="utf-8")
    assert 'network_cmd_enable = "true"' in cfg_text
    assert 'network_cmd_port = "55355"' in cfg_text
    assert 'savestate_auto_load = "false"' in cfg_text
    assert 'savestate_auto_save = "false"' in cfg_text


def test_dungeon_interior_catalog_integrity():
    """Verify all 13 dungeons, 123 chests, unique SRAM flags, and parity with autot.js."""
    import re
    from backend.dungeon_data import DUNGEON_INTERIOR_DATA

    assert len(DUNGEON_INTERIOR_DATA) == 13
    ids = [d["id"] for d in DUNGEON_INTERIOR_DATA]
    assert ids == ["EP", "DP", "ToH", "PoD", "SP", "SW", "TT", "IP", "MM", "TR", "GT", "HC", "CT"]

    total_chests = 0
    seen_pairs: set[tuple[int, int]] = set()
    for d in DUNGEON_INTERIOR_DATA:
        assert d["name_en"] and d["name_es"]
        assert d["ramBytes"] and all(isinstance(b, int) for b in d["ramBytes"])
        assert isinstance(d["smallkey"], int) and 0x4E0 <= d["smallkey"] <= 0x4ED
        assert d["floors"], f"Missing visual floorplan rooms in {d['id']}"
        floor_sts = {r["st"] for fl in d["floors"] for r in fl["rooms"]}
        assert all(0 <= st <= 0xFF for st in floor_sts)
        for item_key in ("map", "compass", "bigkey"):
            off, mask = d[item_key]
            assert 0x364 <= off <= 0x369 and 1 <= mask <= 0xFF
        for ch in d["chests"]:
            pair = (ch["off"], ch["mask"])
            assert 0 <= ch["off"] < 0x500
            assert (ch["off"] >> 1) in floor_sts, f"Chest room missing from floorplan in {d['id']}: {ch['name']}"
            assert ch["mask"] in (0x04, 0x08, 0x10, 0x20, 0x40, 0x80)
            assert ch["name"]
            assert pair not in seen_pairs, f"Duplicate SRAM flag {pair} in {d['id']}"
            seen_pairs.add(pair)
            total_chests += 1
    assert total_chests == 123

    # Verify all ALTTP dungeon dark rooms are included in the visual floorplans
    dark_sts = {r["st"] for d in DUNGEON_INTERIOR_DATA for fl in d["floors"] for r in fl["rooms"] if r.get("dark")}
    for expected_dark in (0xBA, 0x99, 0x19, 0x6A, 0x0B, 0x92, 0x93, 0xB5, 0x32, 0x41, 0x42, 0x22, 0x21, 0xD0, 0xC0):
        assert expected_dark in dark_sts, f"Missing dark room 0x{expected_dark:02X}"

    # Verify all 33 ALTTP pot keys & enemy key drops have unique live SRAM flags and map to floorplan rooms
    total_kd = 0
    seen_kd: set[tuple[int, int]] = set()
    for d in DUNGEON_INTERIOR_DATA:
        floor_sts = {r["st"] for fl in d["floors"] for r in fl["rooms"]}
        for kd in d.get("keyDrops", []):
            pair = (kd["off"], kd["mask"])
            assert kd["mask"] == 0x04
            assert kd["kind"] in ("pot", "enemy")
            assert (kd["off"] >> 1) in floor_sts, f"KeyDrop room missing from floorplan in {d['id']}: {kd['name']}"
            assert pair not in seen_pairs, f"KeyDrop collides with chest SRAM {pair}"
            assert pair not in seen_kd, f"Duplicate KeyDrop SRAM {pair}"
            seen_kd.add(pair)
            total_kd += 1
    assert total_kd == 33

    autot_path = AppPaths().tracker_dir / "js" / "autot.js"
    if autot_path.exists():
        autot_text = autot_path.read_text(encoding="utf-8")
        block = autot_text.split("var dungeonitemlocations =", 1)[1].split("var chestcounts_rom_map", 1)[0]
        autot_pairs = {
            (int(o, 16), int(m, 16))
            for o, m in re.findall(r"\[(0x[0-9a-fA-F]+),\s*(0x[0-9a-fA-F]+)\]", block)
            if int(o, 16) < 0x300
        }
        assert autot_pairs == seen_pairs
