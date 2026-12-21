"""ALTTPR Community Tracker (Dunka) LAN server helper, URL builder, and QR generator."""

from __future__ import annotations

import io
import json
import re
import socket
import time
from typing import Any

import qrcode
import qrcode.image.svg

from .config import AppPaths
from .dungeon_data import DUNGEON_INTERIOR_DATA
from .i18n import normalize_lang, tr

_SPRITE_CACHE: dict[str, tuple[float, dict[str, str], dict[str, str], dict[str, str]]] = {}


def _sprite_slug(text: str) -> str:
    return re.sub(r"[^a-z0-9]+", "_", text.strip().lower()).strip("_")


def resolve_dunka_sprite(paths: AppPaths, sprite_name: str | None) -> str:
    """Map an ALTTPR sprite display name to a valid Dunka tracker CSS class (default 'link')."""
    if not sprite_name or not sprite_name.strip():
        return "link"

    idx_path = paths.tracker_dir / "index.html"
    if not idx_path.exists():
        return "link"

    cache_key = str(idx_path)
    mtime = idx_path.stat().st_mtime
    cached = _SPRITE_CACHE.get(cache_key)
    if cached and cached[0] == mtime:
        _, by_val, by_label, by_slug = cached
    else:
        html = idx_path.read_text(encoding="utf-8", errors="replace")
        m_sel = re.search(r'<select[^>]*id=["\']spriteselect["\'][^>]*>(.*?)</select>', html, re.S | re.I)
        block = m_sel.group(1) if m_sel else ""
        by_val: dict[str, str] = {}
        by_label: dict[str, str] = {}
        by_slug: dict[str, str] = {}
        for val, label in re.findall(r'<option[^>]*value=["\']([^"\']+)["\'][^>]*>(.*?)</option>', block, re.S | re.I):
            v = val.strip()
            lbl = re.sub(r"\s+", " ", label).strip()
            if not v:
                continue
            by_val[v.lower()] = v
            by_label[lbl.lower()] = v
            by_slug[_sprite_slug(v)] = v
            by_slug[_sprite_slug(lbl)] = v
        _SPRITE_CACHE[cache_key] = (mtime, by_val, by_label, by_slug)

    raw = sprite_name.strip()
    low = raw.lower()
    if low in by_val:
        return by_val[low]
    if low in by_label:
        return by_label[low]
    slug = _sprite_slug(raw)
    if slug in by_slug:
        return by_slug[slug]
    return "link"


def detect_lan_ip() -> str:
    """Detect the host's primary local network IP address (without external traffic)."""
    for target in (("192.168.1.1", 80), ("10.255.255.255", 1), ("8.8.8.8", 80)):
        sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        try:
            sock.connect(target)
            ip = sock.getsockname()[0]
            if ip and not ip.startswith("127."):
                return ip
        except OSError:
            pass
        finally:
            sock.close()

    try:
        hostname_ip = socket.gethostbyname(socket.gethostname())
        if hostname_ip and not hostname_ip.startswith("127."):
            return hostname_ip
    except OSError:
        pass
    return "127.0.0.1"


def build_dunka_tracker_query(
    seed_settings: dict[str, Any] | None,
    ws_port: int = 23074,
    map_layout: str = "V",
    autotracking: str = "Y",
    sprite: str = "link",
) -> str:
    """Build Dunka ALTTPR Community Tracker query string (?f=...&d=...&a=...&s=...&p=...).

    map_layout:
      - 'V': Vertical map (ideal for phones in portrait)
      - 'C': Compact map (great for tablets / landscape phones)
      - 'M': Full map (ideal for PC desktop browsers)
      - 'N': Items only (no map)
    """
    opts = seed_settings or {}

    world_state = opts.get("world_state") or opts.get("mode") or "open"
    world = {"open": "O", "standard": "S", "inverted": "I", "retro": "R"}.get(world_state, "O")

    entrance_raw = opts.get("entrance_shuffle") or opts.get("entrances") or "none"
    entrance = "N" if entrance_raw == "none" else "S"

    door_raw = opts.get("door_shuffle", "vanilla")
    door = {"vanilla": "N", "none": "N", "basic": "B", "partitioned": "B", "crossed": "C"}.get(
        door_raw, "N"
    )
    overworld = "N"

    boss_raw = opts.get("boss_shuffle") or opts.get("enemizer", {}).get("boss_shuffle", "none")
    boss = "N" if boss_raw == "none" else "S"

    enemy_raw = opts.get("enemy_shuffle") or opts.get("enemizer", {}).get("enemy_shuffle", "none")
    enemy = "N" if enemy_raw == "none" else "S"

    unknown = "M" if opts.get("spoilers") == "mystery" else "N"

    glitches_raw = opts.get("glitches") or opts.get("glitches_required") or "none"
    if glitches_raw == "overworld_glitches":
        glitches = "M" if world == "I" else "O"
    elif glitches_raw in ("hybrid_major_glitches", "major_glitches", "no_logic"):
        glitches = "M"
    else:
        glitches = "N"

    dungeon_items = opts.get("dungeon_items", "standard")
    shuffled_maps = "1" if dungeon_items in ("mc", "mcs", "full") else "0"
    shuffled_compasses = "1" if dungeon_items in ("mc", "mcs", "full") else "0"
    shuffled_small_keys = "1" if dungeon_items in ("mcs", "full") else "0"
    shuffled_big_keys = "1" if dungeon_items == "full" else "0"

    shopsanity = "N"
    ambrosia = "N"
    non_progressive_bows = "N"
    activated_flute = "N"

    goal_raw = opts.get("goal", "ganon")
    goal = {
        "ganon": "G",
        "fast_ganon": "F",
        "dungeons": "A",
        "pedestal": "P",
        "triforce-hunt": "O",
        "ganonhunt": "O",
        "completionist": "O",
    }.get(goal_raw, "G")

    tower_raw = str(opts.get("tower_open", opts.get("crystals", {}).get("tower", "7")))
    tower = "R" if tower_raw == "random" else "C"
    tower_crystals = "7" if tower_raw == "random" else tower_raw

    ganon_raw = str(opts.get("ganon_open", opts.get("crystals", {}).get("ganon", "7")))
    ganon = "R" if ganon_raw == "random" else "C"
    ganon_crystals = "7" if ganon_raw == "random" else ganon_raw

    weapons_raw = opts.get("weapons", "randomized")
    swords = {
        "randomized": "R",
        "assured": "A",
        "vanilla": "V",
        "swordless": "S",
    }.get(weapons_raw, "R")

    flags_str = (
        f"{world}{entrance}{door}{overworld}{boss}{enemy}{unknown}{glitches}"
        f"{shuffled_maps}{shuffled_compasses}{shuffled_small_keys}{shuffled_big_keys}"
        f"{shopsanity}{ambrosia}{non_progressive_bows}{activated_flute}"
        f"{goal}{tower}{tower_crystals}{ganon}{ganon_crystals}{swords}"
    )

    layout = map_layout if map_layout in ("M", "C", "V", "N") else "V"
    display_str = f"{layout}NNN000000N0"
    autotrack_flag = autotracking if autotracking in ("Y", "C", "N") else "Y"
    autotrack_str = f"{autotrack_flag}{ws_port}"
    starting_items = "0" * 26
    epoch = int(time.time() * 1000)

    return f"f={flags_str}&d={display_str}&a={autotrack_str}&s={starting_items}&p={sprite}&r={epoch}"


def build_tracker_urls(
    lan_ip: str,
    web_port: int,
    ws_port: int,
    seed_settings: dict[str, Any] | None = None,
    sprite: str = "link",
) -> dict[str, str]:
    """Return short redirect URLs (and full Dunka URLs) for mobile, tablet, and PC."""
    root = f"http://{lan_ip}:{web_port}"
    base = f"{root}/tracker"
    return {
        "mobile_url": f"{base}/tracker.html?{build_dunka_tracker_query(seed_settings, ws_port=ws_port, map_layout='V', sprite=sprite)}",
        "compact_url": f"{base}/tracker.html?{build_dunka_tracker_query(seed_settings, ws_port=ws_port, map_layout='C', sprite=sprite)}",
        "desktop_url": f"{base}/tracker.html?{build_dunka_tracker_query(seed_settings, ws_port=ws_port, map_layout='M', sprite=sprite)}",
        "configurator_url": f"{base}/index.html",
        "short_mobile_url": f"{root}/m",
        "short_compact_url": f"{root}/c",
        "short_desktop_url": f"{root}/pc",
        "short_config_url": f"{root}/config",
        "sni_ws_url": f"ws://{lan_ip}:{ws_port}",
        "lan_ui_url": f"{root}/",
    }


def render_qr_svg(data: str) -> str:
    """Render a clean inline SVG QR code without requiring Pillow."""
    qr = qrcode.QRCode(
        version=None,
        error_correction=qrcode.constants.ERROR_CORRECT_M,
        box_size=8,
        border=2,
    )
    qr.add_data(data)
    qr.make(fit=True)
    img = qr.make_image(image_factory=qrcode.image.svg.SvgPathImage)
    buf = io.BytesIO()
    img.save(buf)
    return buf.getvalue().decode("utf-8")


def get_patched_autot_js(paths: AppPaths) -> str:
    """Serve Dunka tracker's autot.js patched for same-origin /ws/sni proxy + live dungeon/room hooks."""
    autot_path = paths.tracker_dir / "js" / "autot.js"
    source = autot_path.read_text(encoding="utf-8", errors="replace")

    # 1. Connect via same host & port (/ws/sni proxy in FastAPI)
    patched = source.replace(
        'host="ws://localhost:" + flags.trackingport',
        'host=(window.location.protocol === "https:" ? "wss://" : "ws://") + window.location.host + "/ws/sni"',
    )

    # 2. Auto-retry cleanly every 3s if SNI has no emulator yet or connection drops
    patched = patched.replace(
        'autotrackSetStatus("Disconnected: " + event.reason);',
        'window.__alttprRomIdLoaded = false; autotrackSetStatus("Waiting for Steam Deck / RetroArch..."); '
        'if (autotrackReconnectTimer === null) { autotrackReconnectTimer = setTimeout(function() { autotrackReconnectTimer = null; autotrackConnect(autotrackHost); }, 3000); }',
    )
    patched = patched.replace(
        'autotrackSetStatus("No device found");',
        'window.__alttprRomIdLoaded = false; autotrackSetStatus("Connected to Deck - waiting for RetroArch..."); '
        'if (autotrackReconnectTimer === null) { autotrackReconnectTimer = setTimeout(function() { autotrackReconnectTimer = null; autotrackConnect(autotrackHost); }, 3000); }',
    )

    # 2b. Track actual bomb count from SRAM 0x343 without turning items.bomb off in Dunka logic
    #     (you can always get bombs in ALTTPR; our HUD highlights bomb spots in purple when at 0 bombs)
    patched = patched.replace(
        'if (changed(0x343)) // Bombs\n        setitem("bomb", data[0x343] > 0);',
        'window.__alttprBombCount = data[0x343];\n    if (!items.bomb) setitem("bomb", true);',
    )

    # 3. Expose live SRAM buffer + active dungeon ID ($7E040C) + active room ID ($7E00A0)
    old_track_tail = (
        "                autotrackDoTracking(data);\n"
        "                autotrackPrevData = data;\n"
        "\t\t\t\trequestcounter = 0;\n"
        "\t\t\t\thandleNextRomRequest();"
    )
    new_track_tail = (
        "                autotrackDoTracking(data);\n"
        "                autotrackPrevData = data;\n"
        "                window.__alttprLiveSram = data;\n"
        "                var finishCycle = function () {\n"
        "                    if (!window.__alttprRomIdLoaded) {\n"
        "                        window.__alttprRomIdLoaded = true;\n"
        "                        snesread(0x007FC0, 21, function (evRom) {\n"
        "                            var rbRom = new Uint8Array(evRom.data);\n"
        "                            var title = '';\n"
        "                            for (var ri = 0; ri < rbRom.length; ri++) {\n"
        "                                var c = rbRom[ri];\n"
        "                                if (c >= 32 && c <= 126) title += String.fromCharCode(c);\n"
        "                            }\n"
        "                            var clean = title.trim().replace(/[^a-zA-Z0-9_.-]+/g, '_').slice(0, 48);\n"
        "                            if (clean) {\n"
        "                                window.__alttprRomId = 'rom_' + clean;\n"
        "                                if (window.__alttprOnRomId) window.__alttprOnRomId(window.__alttprRomId);\n"
        "                            }\n"
        "                            requestcounter = 0;\n"
        "                            handleNextRomRequest();\n"
        "                        });\n"
        "                    } else {\n"
        "                        requestcounter = 0;\n"
        "                        handleNextRomRequest();\n"
        "                    }\n"
        "                };\n"
        "                if (gamemode === 0x07) {\n"
        "                    snesread(WRAM_START + 0x040C, 1, function (event4) {\n"
        "                        window.__alttprDungeonByte = new Uint8Array(event4.data)[0];\n"
        "                        snesread(WRAM_START + 0x00A0, 2, function (event5) {\n"
        "                            var rb = new Uint8Array(event5.data);\n"
        "                            window.__alttprCurrentRoom = rb[0] | (rb[1] << 8);\n"
        "                            if (window.__alttprOnSramUpdate) window.__alttprOnSramUpdate(data, window.__alttprDungeonByte, window.__alttprCurrentRoom);\n"
        "                            finishCycle();\n"
        "                        });\n"
        "                    });\n"
        "                } else {\n"
        "                    window.__alttprDungeonByte = 0xFF;\n"
        "                    window.__alttprCurrentRoom = -1;\n"
        "                    if (window.__alttprOnSramUpdate) window.__alttprOnSramUpdate(data, 0xFF, -1);\n"
        "                    finishCycle();\n"
        "                }"
    )
    patched = patched.replace(old_track_tail, new_track_tail)
    return patched


def probe_retroarch_udp(udp_port: int = 55355) -> dict[str, Any]:
    """Send a quick UDP VERSION command to RetroArch to confirm network_cmd_enable is live."""
    sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    sock.settimeout(0.35)
    try:
        sock.sendto(b"VERSION\n", ("127.0.0.1", udp_port))
        data, _ = sock.recvfrom(256)
        return {"reachable": True, "reply": data.decode("utf-8", errors="replace").strip()}
    except OSError:
        return {"reachable": False, "reply": ""}
    finally:
        sock.close()


def get_patched_tracker_index_html(paths: AppPaths, ws_port: int = 23074) -> str:
    """Serve Dunka tracker's index.html pre-defaulted to SNI port & auto-tracking on."""
    idx_path = paths.tracker_dir / "index.html"
    html = idx_path.read_text(encoding="utf-8", errors="replace")
    html = html.replace('value="8080"', f'value="{ws_port}"')
    return html


def get_patched_tracker_html(paths: AppPaths, lang: str = "en") -> str:
    """Serve tracker.html with EmoTracker-style HUD, visual dungeon maps, boss picker & auto-save."""
    tracker_path = paths.tracker_dir / "tracker.html"
    html = tracker_path.read_text(encoding="utf-8", errors="replace")

    viewport_snippet = (
        '<meta name="viewport" content="width=device-width, initial-scale=1.0, user-scalable=yes">\n'
        "<style>html, body { touch-action: manipulation; }</style>\n"
    )
    if "<head>" in html and 'name="viewport"' not in html:
        html = html.replace("<head>", "<head>\n" + viewport_snippet, 1)
    if "</head>" in html and "alttpr-emo.css" not in html:
        html = html.replace("</head>", '<link rel="stylesheet" type="text/css" href="alttpr-emo.css">\n</head>', 1)

    eff_lang = normalize_lang(lang)
    strings = {
        "awakeTitle": tr(eff_lang, "tracker_awake_title"),
        "awakeOff": tr(eff_lang, "tracker_awake_off"),
        "awakeOn": tr(eff_lang, "tracker_awake_on"),
        "tagTitle": tr(eff_lang, "tracker_tag_title"),
        "tagOff": tr(eff_lang, "tracker_tag_off"),
        "tagOn": tr(eff_lang, "tracker_tag_on"),
        "pickerClear": tr(eff_lang, "tracker_picker_clear"),
        "pickerClose": tr(eff_lang, "tracker_picker_close"),
        "pickerHint": tr(eff_lang, "tracker_picker_hint"),
        "dunBtn": tr(eff_lang, "tracker_dun_btn"),
        "dunTitle": tr(eff_lang, "tracker_dun_title"),
        "dunAutoFollow": tr(eff_lang, "tracker_dun_autofollow"),
        "dunRemaining": tr(eff_lang, "tracker_dun_remaining"),
        "dunAll": tr(eff_lang, "tracker_dun_all"),
        "dunMap": tr(eff_lang, "tracker_dun_map"),
        "dunCompass": tr(eff_lang, "tracker_dun_compass"),
        "dunBigKey": tr(eff_lang, "tracker_dun_bigkey"),
        "dunKeys": tr(eff_lang, "tracker_dun_keys"),
        "dunHere": tr(eff_lang, "tracker_dun_live_here"),
        "dunAllCleared": tr(eff_lang, "tracker_dun_all_cleared"),
        "dunManualHint": tr(eff_lang, "tracker_dun_manual_hint"),
        "dunViewMap": tr(eff_lang, "tracker_dun_view_map"),
        "dunViewList": tr(eff_lang, "tracker_dun_view_list"),
        "redHide": tr(eff_lang, "tracker_red_hide"),
        "redShow": tr(eff_lang, "tracker_red_show"),
        "layoutEmo": tr(eff_lang, "tracker_layout_emo"),
        "layoutClassic": tr(eff_lang, "tracker_layout_classic"),
        "saved": tr(eff_lang, "tracker_saved"),
        "saving": tr(eff_lang, "tracker_saving"),
        "resetBtn": tr(eff_lang, "tracker_reset_btn"),
        "resetConfirm": tr(eff_lang, "tracker_reset_confirm"),
        "bossTitle": tr(eff_lang, "tracker_boss_title"),
        "bossDefeated": tr(eff_lang, "tracker_boss_defeated"),
        "bossUndefeated": tr(eff_lang, "tracker_boss_undefeated"),
        "bossUnknown": tr(eff_lang, "tracker_boss_unknown"),
        "legendGreen": tr(eff_lang, "tracker_legend_green"),
        "legendBlue": tr(eff_lang, "tracker_legend_blue"),
        "legendYellow": tr(eff_lang, "tracker_legend_yellow"),
        "legendOrange": tr(eff_lang, "tracker_legend_orange"),
        "legendNoBombs": tr(eff_lang, "tracker_legend_nobombs"),
        "legendBossUnk": tr(eff_lang, "tracker_legend_boss_unk"),
        "roomDark": tr(eff_lang, "tracker_room_dark"),
        "roomZoomHint": tr(eff_lang, "tracker_room_zoom_hint"),
        "dunKeyDrops": tr(eff_lang, "tracker_dun_keydrops"),
        "keyDropPot": tr(eff_lang, "tracker_keydrop_pot"),
        "keyDropEnemy": tr(eff_lang, "tracker_keydrop_enemy"),
    }

    dungeons_payload = [
        {
            "id": d["id"],
            "dunkaIndex": d["dunkaIndex"],
            "ramBytes": d["ramBytes"],
            "name": d["name_es"] if eff_lang == "es" else d["name_en"],
            "map": d["map"],
            "compass": d["compass"],
            "bigkey": d["bigkey"],
            "smallkey": d["smallkey"],
            "floors": d["floors"],
            "chests": d["chests"],
            "keyDrops": d.get("keyDrops", []),
        }
        for d in DUNGEON_INTERIOR_DATA
    ]

    cfg_json = json.dumps({"lang": eff_lang, "strings": strings, "dungeons": dungeons_payload}, ensure_ascii=False)

    overlay_snippet = f"""
<!-- ALTTPR Deck: EmoTracker HUD, Visual Dungeon Interior Maps, Boss Picker & Auto-Save -->
<div id="alttpr-float-bar">
  <button id="alttpr-dun-btn" class="alttpr-float-pill" type="button" title="{strings['dunTitle']}">{strings['dunBtn']}</button>
  <button id="alttpr-tag-mode-btn" class="alttpr-float-pill" type="button" title="{strings['tagTitle']}">{strings['tagOff']}</button>
  <button id="alttpr-red-btn" class="alttpr-float-pill" type="button">{strings['redShow']}</button>
  <button id="alttpr-view-btn" class="alttpr-float-pill" type="button">{strings['layoutEmo']}</button>
  <span id="alttpr-save-pill" class="alttpr-float-pill">{strings['saved']}</span>
  <button id="alttpr-reset-btn" class="alttpr-float-pill" type="button">{strings['resetBtn']}</button>
  <button id="alttpr-awake-btn" class="alttpr-float-pill" type="button" title="{strings['awakeTitle']}">{strings['awakeOff']}</button>
</div>
<video id="alttpr-awake-video" src="/keepawake.mp4" loop playsinline webkit-playsinline preload="none"></video>
<div id="alttpr-dun-backdrop" role="dialog" aria-label="{strings['dunTitle']}">
  <div id="alttpr-dun-panel">
    <div class="alttpr-dun-top">
      <div class="alttpr-dun-heading" id="alttpr-dun-heading">{strings['dunTitle']}</div>
      <button type="button" class="alttpr-dun-close-x" id="alttpr-dun-close">✕</button>
    </div>
    <div class="alttpr-dun-tabs" id="alttpr-dun-tabs"></div>
    <div class="alttpr-dun-controls">
      <button type="button" class="alttpr-dun-chip active" id="alttpr-dun-follow">{strings['dunAutoFollow']}</button>
      <button type="button" class="alttpr-dun-chip" id="alttpr-dun-view">{strings['dunViewList']}</button>
      <button type="button" class="alttpr-dun-chip" id="alttpr-dun-filter" style="display:none">{strings['dunRemaining']}</button>
    </div>
    <div class="alttpr-dun-stats" id="alttpr-dun-stats"></div>
    <div class="alttpr-dun-body" id="alttpr-dun-body"></div>
    <div class="alttpr-dun-note">{strings['roomZoomHint']}</div>
  </div>
</div>
<div id="alttpr-room-zoom-backdrop" role="dialog" aria-modal="true">
  <div id="alttpr-room-zoom-modal">
    <div class="alttpr-dun-top">
      <div class="alttpr-dun-heading" id="alttpr-room-zoom-title">🗺 Room</div>
      <button type="button" class="alttpr-dun-close-x" id="alttpr-room-zoom-close">✕</button>
    </div>
    <div class="alttpr-room-zoom-stage" id="alttpr-room-zoom-stage"></div>
    <div class="alttpr-room-zoom-chests" id="alttpr-room-zoom-chests"></div>
    <div class="alttpr-tag-foot">
      <button type="button" class="alttpr-foot-btn" id="alttpr-room-zoom-prev">◀</button>
      <button type="button" class="alttpr-foot-btn" id="alttpr-room-zoom-next">▶</button>
      <button type="button" class="alttpr-foot-btn" id="alttpr-room-zoom-done">✕ {strings['pickerClose']}</button>
    </div>
  </div>
</div>
<div id="alttpr-tag-backdrop" role="dialog" aria-modal="true">
  <div id="alttpr-tag-modal">
    <div class="alttpr-tag-head">
      <div class="alttpr-tag-title" id="alttpr-tag-title">📍 Location</div>
    </div>
    <div class="alttpr-tag-hint">{strings['pickerHint']}</div>
    <div class="alttpr-quick-spots" id="alttpr-quick-spots"></div>
    <div class="alttpr-item-grid" id="alttpr-item-grid"></div>
    <div class="alttpr-tag-foot">
      <button type="button" class="alttpr-foot-btn danger" id="alttpr-tag-clear">🗑 {strings['pickerClear']}</button>
      <button type="button" class="alttpr-foot-btn" id="alttpr-tag-close">✕ {strings['pickerClose']}</button>
    </div>
  </div>
</div>
<div id="alttpr-boss-backdrop" role="dialog" aria-modal="true">
  <div id="alttpr-boss-modal">
    <div class="alttpr-tag-head">
      <div class="alttpr-tag-title" id="alttpr-boss-title">👑 {strings['bossTitle']}</div>
    </div>
    <div class="alttpr-boss-grid" id="alttpr-boss-grid"></div>
    <div class="alttpr-tag-foot">
      <button type="button" class="alttpr-foot-btn success" id="alttpr-boss-defeat">✓ {strings['bossDefeated']}</button>
      <button type="button" class="alttpr-foot-btn" id="alttpr-boss-close">✕ {strings['pickerClose']}</button>
    </div>
  </div>
</div>
<script>window.__ALTTPR_DECK_CFG = {cfg_json};</script>
<script src="alttpr-emo.js"></script>
"""
    if "</body>" in html and "alttpr-awake-btn" not in html:
        html = html.replace("</body>", overlay_snippet + "\n</body>", 1)
    return html
