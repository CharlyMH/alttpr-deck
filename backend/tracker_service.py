"""ALTTPR Community Tracker (Dunka) LAN server helper, URL builder, and QR generator."""

from __future__ import annotations

import io
import re
import socket
import time
from typing import Any

import qrcode
import qrcode.image.svg

from .config import AppPaths
from .i18n import tr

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
    """Serve Dunka tracker's autot.js patched for same-origin /ws/sni proxy + auto-reconnect."""
    autot_path = paths.tracker_dir / "js" / "autot.js"
    source = autot_path.read_text(encoding="utf-8", errors="replace")

    # 1. Connect via same host & port (/ws/sni proxy in FastAPI) so Brave/mobile browsers
    #    and SteamOS firewalls never block cross-port WebSockets.
    patched = source.replace(
        'host="ws://localhost:" + flags.trackingport',
        'host=(window.location.protocol === "https:" ? "wss://" : "ws://") + window.location.host + "/ws/sni"',
    )

    # 2. Auto-retry cleanly every 3s if SNI has no emulator yet or connection drops
    patched = patched.replace(
        'autotrackSetStatus("Disconnected: " + event.reason);',
        'autotrackSetStatus("Waiting for Steam Deck / RetroArch..."); '
        'if (autotrackReconnectTimer === null) { autotrackReconnectTimer = setTimeout(function() { autotrackReconnectTimer = null; autotrackConnect(autotrackHost); }, 3000); }',
    )
    patched = patched.replace(
        'autotrackSetStatus("No device found");',
        'autotrackSetStatus("Connected to Deck - waiting for RetroArch..."); '
        'if (autotrackReconnectTimer === null) { autotrackReconnectTimer = setTimeout(function() { autotrackReconnectTimer = null; autotrackConnect(autotrackHost); }, 3000); }',
    )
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
    """Serve tracker.html with mobile viewport scaling and a 1-tap Screen Wake Lock widget."""
    tracker_path = paths.tracker_dir / "tracker.html"
    html = tracker_path.read_text(encoding="utf-8", errors="replace")
    viewport_snippet = (
        '<meta name="viewport" content="width=device-width, initial-scale=0.85, user-scalable=yes">\n'
        "<style>html, body { touch-action: manipulation; }</style>\n"
    )
    if "<head>" in html and 'name="viewport"' not in html:
        html = html.replace("<head>", "<head>\n" + viewport_snippet, 1)

    awake_title = tr(lang, "tracker_awake_title")
    awake_off = tr(lang, "tracker_awake_off")
    awake_on = tr(lang, "tracker_awake_on")
    tag_title = tr(lang, "tracker_tag_title")
    tag_off = tr(lang, "tracker_tag_off")
    tag_on = tr(lang, "tracker_tag_on")
    picker_clear = tr(lang, "tracker_picker_clear")
    picker_close = tr(lang, "tracker_picker_close")
    picker_hint = tr(lang, "tracker_picker_hint")

    keep_awake_snippet = f"""
<!-- ALTTPR Deck: Mobile Toolbar (Screen Keep-Awake + Touch Item Tagger) -->
<style>
  #alttpr-float-bar {{
    position: fixed;
    right: 8px;
    top: 8px;
    z-index: 99999;
    display: flex;
    align-items: center;
    gap: 6px;
  }}
  .alttpr-float-pill {{
    padding: 6px 10px;
    border-radius: 999px;
    border: 1px solid rgba(255,255,255,0.28);
    background: rgba(20, 24, 34, 0.88);
    color: #e2e8f0;
    font: 600 12px/1.1 system-ui, -apple-system, sans-serif;
    cursor: pointer;
    box-shadow: 0 2px 8px rgba(0,0,0,0.45);
    user-select: none;
    -webkit-tap-highlight-color: transparent;
  }}
  #alttpr-awake-btn.active {{
    background: rgba(16, 120, 74, 0.92);
    border-color: rgba(110, 231, 183, 0.7);
    color: #ffffff;
  }}
  #alttpr-tag-mode-btn.active {{
    background: rgba(217, 155, 24, 0.95);
    border-color: rgba(255, 224, 130, 0.9);
    color: #141105;
  }}
  #alttpr-awake-video {{
    position: fixed;
    right: 0;
    bottom: 0;
    width: 16px;
    height: 16px;
    opacity: 0.01;
    pointer-events: none;
    z-index: -1;
  }}
  .alttpr-map-tag-wrap {{
    position: absolute;
    inset: 0;
    display: flex;
    align-items: center;
    justify-content: center;
    gap: 1px;
    pointer-events: none;
    z-index: 6;
  }}
  .alttpr-map-tag-wrap img {{
    width: 84%;
    height: 84%;
    max-width: 19px;
    max-height: 19px;
    object-fit: contain;
    image-rendering: pixelated;
    filter: drop-shadow(0 0 2px #000) drop-shadow(0 0 1px #000);
  }}
  .alttpr-map-tag-wrap.multi img {{
    width: 68%;
    height: 68%;
    max-width: 15px;
    max-height: 15px;
  }}
  .dungeon .alttpr-map-tag-wrap {{
    inset: auto -4px -4px auto;
    background: rgba(12, 18, 24, 0.88);
    border: 1px solid #ffd866;
    border-radius: 5px;
    padding: 1px 2px;
  }}
  .dungeon .alttpr-map-tag-wrap img {{
    width: 16px;
    height: 16px;
  }}
  .opened > .alttpr-map-tag-wrap {{
    display: none;
  }}
  #alttpr-tag-backdrop {{
    position: fixed;
    inset: 0;
    z-index: 100000;
    background: rgba(6, 10, 16, 0.72);
    display: none;
    align-items: center;
    justify-content: center;
    padding: 12px;
    box-sizing: border-box;
  }}
  #alttpr-tag-backdrop.open {{
    display: flex;
  }}
  #alttpr-tag-modal {{
    width: 100%;
    max-width: 390px;
    max-height: 88vh;
    overflow-y: auto;
    background: #131d27;
    border: 1px solid #35506b;
    border-radius: 14px;
    padding: 12px;
    color: #eef4fa;
    font-family: system-ui, -apple-system, sans-serif;
    box-shadow: 0 12px 32px rgba(0, 0, 0, 0.65);
  }}
  .alttpr-tag-head {{
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 8px;
    margin-bottom: 6px;
  }}
  .alttpr-tag-title {{
    font-size: 14px;
    font-weight: 700;
    color: #f0c44d;
  }}
  .alttpr-tag-hint {{
    font-size: 11.5px;
    color: #9bb0c5;
    margin-bottom: 8px;
  }}
  .alttpr-quick-spots {{
    display: flex;
    flex-wrap: wrap;
    gap: 5px;
    margin-bottom: 10px;
  }}
  .alttpr-spot-chip {{
    padding: 4px 8px;
    border-radius: 999px;
    border: 1px solid #2e455c;
    background: #1b2a38;
    color: #cfe0f0;
    font-size: 11px;
    font-weight: 600;
    cursor: pointer;
  }}
  .alttpr-spot-chip.active {{
    background: #f0c44d;
    border-color: #ffe082;
    color: #151205;
  }}
  .alttpr-item-grid {{
    display: grid;
    grid-template-columns: repeat(6, 1fr);
    gap: 6px;
  }}
  .alttpr-pick-btn {{
    height: 46px;
    border-radius: 9px;
    border: 1px solid #2b4054;
    background: #1a2734;
    display: flex;
    align-items: center;
    justify-content: center;
    cursor: pointer;
    padding: 4px;
    -webkit-tap-highlight-color: transparent;
  }}
  .alttpr-pick-btn.active {{
    border-color: #f0c44d;
    background: rgba(240, 196, 77, 0.22);
  }}
  .alttpr-pick-btn img {{
    width: 30px;
    height: 30px;
    object-fit: contain;
    image-rendering: pixelated;
  }}
  .alttpr-tag-foot {{
    display: flex;
    justify-content: space-between;
    gap: 8px;
    margin-top: 10px;
  }}
  .alttpr-foot-btn {{
    flex: 1;
    padding: 9px 10px;
    border-radius: 9px;
    border: 1px solid #35506b;
    background: #203447;
    color: #eef4fa;
    font-weight: 700;
    font-size: 13px;
    cursor: pointer;
  }}
  .alttpr-foot-btn.danger {{
    background: rgba(220, 76, 76, 0.25);
    border-color: rgba(229, 91, 91, 0.6);
    color: #ffb4b4;
  }}
</style>
<div id="alttpr-float-bar">
  <button id="alttpr-tag-mode-btn" class="alttpr-float-pill" type="button" title="{tag_title}">{tag_off}</button>
  <button id="alttpr-awake-btn" class="alttpr-float-pill" type="button" title="{awake_title}">{awake_off}</button>
</div>
<video id="alttpr-awake-video" src="/keepawake.mp4" loop playsinline webkit-playsinline preload="none"></video>
<div id="alttpr-tag-backdrop" role="dialog" aria-modal="true">
  <div id="alttpr-tag-modal">
    <div class="alttpr-tag-head">
      <div class="alttpr-tag-title" id="alttpr-tag-title">📍 Location</div>
    </div>
    <div class="alttpr-tag-hint">{picker_hint}</div>
    <div class="alttpr-quick-spots" id="alttpr-quick-spots"></div>
    <div class="alttpr-item-grid" id="alttpr-item-grid"></div>
    <div class="alttpr-tag-foot">
      <button type="button" class="alttpr-foot-btn danger" id="alttpr-tag-clear">🗑 {picker_clear}</button>
      <button type="button" class="alttpr-foot-btn" id="alttpr-tag-close">✕ {picker_close}</button>
    </div>
  </div>
</div>
<script>
(function() {{
  var btn = document.getElementById("alttpr-awake-btn");
  var vid = document.getElementById("alttpr-awake-video");
  if (!btn || !vid) return;
  var enabled = false;
  var wakeLock = null;

  function updateUI() {{
    btn.classList.toggle("active", enabled);
    btn.textContent = enabled ? "{awake_on}" : "{awake_off}";
  }}

  async function acquire() {{
    var ok = false;
    if ("wakeLock" in navigator && navigator.wakeLock && navigator.wakeLock.request) {{
      try {{
        wakeLock = await navigator.wakeLock.request("screen");
        wakeLock.addEventListener("release", function() {{ wakeLock = null; }});
        ok = true;
      }} catch (e) {{}}
    }}
    if (!ok) {{
      try {{
        vid.muted = false;
        vid.volume = 0.01;
        await vid.play();
        ok = true;
      }} catch (e) {{
        try {{
          vid.muted = true;
          await vid.play();
          ok = true;
        }} catch (e2) {{}}
      }}
    }}
    enabled = ok;
    updateUI();
  }}

  async function release() {{
    enabled = false;
    if (wakeLock) {{
      try {{ await wakeLock.release(); }} catch (e) {{}}
      wakeLock = null;
    }}
    try {{ vid.pause(); }} catch (e) {{}}
    updateUI();
  }}

  btn.addEventListener("click", function(ev) {{
    ev.stopPropagation();
    if (enabled) release(); else acquire();
  }});

  document.addEventListener("visibilitychange", function() {{
    if (enabled && document.visibilityState === "visible") {{
      acquire();
    }}
  }});

  if ("wakeLock" in navigator && navigator.wakeLock && window.isSecureContext) {{
    acquire();
  }} else {{
    updateUI();
  }}
}})();
</script>
<!-- ALTTPR Deck: Render pixel-art item icons on map locations + mobile touch picker -->
<script>
(function() {{
  var ICON_MAP = {{
    "Flute": "images/items/flute.png",
    "Flute (active)": "images/items/flute.png",
    "Hammer": "images/items/hammer.png",
    "Hookshot": "images/items/hookshot.png",
    "Mushroom": "images/items/mushroom.png",
    "Powder": "images/items/powder.png",
    "Bombos": "images/items/bombos.png",
    "Ether": "images/items/ether.png",
    "Quake": "images/items/quake.png",
    "Lamp": "images/items/lantern.png",
    "Shovel": "images/items/shovel.png",
    "Cape": "images/items/cape.png",
    "Flippers": "images/items/flippers.png",
    "Fire Rod": "images/items/firerod.png",
    "Ice Rod": "images/items/icerod.png",
    "Cane of Somaria": "images/items/somaria.png",
    "Cane of Byrna": "images/items/byrna.png",
    "Mirror": "images/items/mirror.png",
    "Book of Mudora": "images/items/book.png",
    "Moon Pearl": "images/items/moonpearl.png",
    "Bug Net": "images/items/net.png",
    "Blue Boomerang": "images/items/boomerang1.png",
    "Red Boomerang": "images/items/boomerang2.png",
    "Pegasus Boots": "images/items/boots.png",
    "Half Magic": "images/items/magic.png",
    "Quarter Magic": "images/items/magic.png",
    "Bow": "images/items/bow2.png",
    "Silver Arrows": "images/items/bow1.png",
    "Bow And Silver Arrows": "images/items/bow3.png",
    "Sword": "images/items/sword1.png",
    "Shield": "images/items/shield1.png",
    "Armor": "images/sprites/link_tunic2.png",
    "Gloves": "images/items/glove1.png",
    "Bottle": "images/items/bottle1.png",
    "Bottle (Red Potion)": "images/items/bottle2.png",
    "Bottle (Green Potion)": "images/items/bottle3.png",
    "Bottle (Blue Potion)": "images/items/bottle4.png",
    "Bottle (Bee)": "images/items/bottle5.png",
    "Bottle (Gold Bee)": "images/items/bottle6.png",
    "Bottle (Fairy)": "images/items/bottle7.png",
    "3 Bombs": "images/items/bomb.png",
    "10 Bombs": "images/items/bomb.png",
    "Heart Container": "images/items/heartcontainer.png",
    "Sanctuary Heart": "images/items/heartcontainer.png",
    "TT Bomb Floor": "images/dungeons/bombablefloor1.png",
    "Big Key": "images/dungeons/bigkey.png",
    "Small Key": "images/dungeons/smallkeyfull.png"
  }};

  var PICKER_ITEMS = [
    "Flute", "Pegasus Boots", "Hookshot", "Hammer", "Mirror", "Lamp",
    "Fire Rod", "Ice Rod", "Cane of Somaria", "Cane of Byrna", "Cape", "Flippers",
    "Moon Pearl", "Book of Mudora", "Shovel", "Powder", "Mushroom", "Bug Net",
    "Bombos", "Ether", "Quake", "Bow", "Silver Arrows", "Sword",
    "Gloves", "Bottle", "Blue Boomerang", "Half Magic", "Big Key", "Small Key"
  ];

  var QUICK_SPOT_KEYWORDS = [
    {{ label: "Lumberjack", match: "lumberjack tree" }},
    {{ label: "Pedestal", match: "master sword pedestal" }},
    {{ label: "Spectacle Rock", match: "spectacle rock" }},
    {{ label: "Floating Island", match: "floating island" }},
    {{ label: "Zora", match: "king zora" }},
    {{ label: "Bombos", match: "bombos tablet" }},
    {{ label: "Ether", match: "ether tablet" }},
    {{ label: "Library", match: "library" }}
  ];

  var tagMode = false;
  var activeTarget = null;
  var suppressNextClick = false;
  var longPressTimer = null;
  var touchStartX = 0;
  var touchStartY = 0;

  var tagBtn = document.getElementById("alttpr-tag-mode-btn");
  var backdrop = document.getElementById("alttpr-tag-backdrop");
  var titleEl = document.getElementById("alttpr-tag-title");
  var spotsEl = document.getElementById("alttpr-quick-spots");
  var gridEl = document.getElementById("alttpr-item-grid");
  var clearBtn = document.getElementById("alttpr-tag-clear");
  var closeBtn = document.getElementById("alttpr-tag-close");

  function iconForName(rawName) {{
    var name = (rawName || "").trim();
    if (!name) return null;
    if (ICON_MAP[name]) return ICON_MAP[name];
    if (name.indexOf("Bottle") === 0) return "images/items/bottle1.png";
    if (name.indexOf("Big Key") !== -1) return "images/dungeons/bigkey.png";
    if (name.indexOf("Key") !== -1) return "images/dungeons/smallkeyfull.png";
    return null;
  }}

  function cleanCaption(raw) {{
    return String(raw || "").replace(/\\{{[^}}]+\\}}/g, "").replace(/\\s+/g, " ").trim();
  }}

  function renderTagOverlay(el, content, isOpened) {{
    if (!el) return;
    var show = !isOpened && Boolean(content && content.trim());
    var sig = show ? content.trim() : "";
    if (el.dataset.alttprTagSig === sig) return;
    el.dataset.alttprTagSig = sig;

    var old = el.querySelector(".alttpr-map-tag-wrap");
    if (old) old.remove();
    if (!show) return;

    var parts = sig.split(",");
    var icons = [];
    for (var i = 0; i < parts.length; i++) {{
      var src = iconForName(parts[i]);
      if (src) icons.push({{ src: src, name: parts[i].trim() }});
    }}
    if (!icons.length) return;

    var wrap = document.createElement("span");
    wrap.className = "alttpr-map-tag-wrap" + (icons.length > 1 ? " multi" : "");
    var maxIcons = Math.min(icons.length, 3);
    for (var j = 0; j < maxIcons; j++) {{
      var img = document.createElement("img");
      img.src = icons[j].src;
      img.alt = icons[j].name;
      wrap.appendChild(img);
    }}
    el.appendChild(wrap);
  }}

  function syncTaggedMapIcons() {{
    if (window.spoilerLoaded) return;
    if (Array.isArray(window.chests)) {{
      for (var i = 0; i < window.chests.length; i++) {{
        var c = window.chests[i];
        if (!c) continue;
        var el = document.getElementById("locationMap" + i);
        if (el) renderTagOverlay(el, c.content || "", Boolean(c.is_opened));
      }}
    }}
    if (Array.isArray(window.dungeons)) {{
      for (var d = 0; d < window.dungeons.length; d++) {{
        var dg = window.dungeons[d];
        if (!dg) continue;
        var del = document.getElementById("dungeon" + d);
        if (del) renderTagOverlay(del, dg.content || "", Boolean(dg.is_beaten && window.items && window.items["chest" + d] === 0));
      }}
    }}
  }}

  function findTargetFromElement(node) {{
    var cur = node;
    while (cur && cur !== document.body) {{
      if (cur.id) {{
        var mLoc = /^locationMap(\\d+)$/.exec(cur.id);
        if (mLoc) return {{ kind: "chest", index: parseInt(mLoc[1], 10) }};
        var mDun = /^dungeon(\\d+)$/.exec(cur.id);
        if (mDun) return {{ kind: "dungeon", index: parseInt(mDun[1], 10) }};
      }}
      cur = cur.parentElement;
    }}
    return null;
  }}

  function findNearestMapTarget(clientX, clientY, maxDist) {{
    var best = null;
    var bestDist = maxDist;
    var nodes = document.querySelectorAll('[id^="locationMap"], [id^="dungeon"]');
    for (var i = 0; i < nodes.length; i++) {{
      var el = nodes[i];
      if (!el.offsetParent || el.classList.contains("opened")) continue;
      var r = el.getBoundingClientRect();
      if (r.width === 0 || r.height === 0) continue;
      var cx = r.left + r.width / 2;
      var cy = r.top + r.height / 2;
      var dist = Math.hypot(clientX - cx, clientY - cy);
      if (dist < bestDist) {{
        var t = findTargetFromElement(el);
        if (t) {{
          bestDist = dist;
          best = t;
        }}
      }}
    }}
    return best;
  }}

  function getTargetObj(target) {{
    if (!target) return null;
    if (target.kind === "chest" && Array.isArray(window.chests)) return window.chests[target.index] || null;
    if (target.kind === "dungeon" && Array.isArray(window.dungeons)) return window.dungeons[target.index] || null;
    return null;
  }}

  function renderPicker() {{
    var obj = getTargetObj(activeTarget);
    if (!obj) return;
    var existing = (obj.content || "").split(",").map(function(s) {{ return s.trim(); }}).filter(Boolean);
    titleEl.textContent = "📍 " + cleanCaption(obj.caption || ("#" + activeTarget.index)) + (existing.length ? " (" + existing.join(", ") + ")" : "");

    // Quick-switch peekable spots row
    spotsEl.innerHTML = "";
    if (Array.isArray(window.chests)) {{
      for (var s = 0; s < QUICK_SPOT_KEYWORDS.length; s++) {{
        var kw = QUICK_SPOT_KEYWORDS[s];
        var foundIdx = -1;
        for (var ci = 0; ci < window.chests.length; ci++) {{
          var cc = window.chests[ci];
          if (cc && !cc.is_opened && String(cc.caption || "").toLowerCase().indexOf(kw.match) !== -1) {{
            foundIdx = ci;
            break;
          }}
        }}
        if (foundIdx >= 0) {{
          (function(idx, lbl) {{
            var b = document.createElement("button");
            b.type = "button";
            b.className = "alttpr-spot-chip" + (activeTarget.kind === "chest" && activeTarget.index === idx ? " active" : "");
            b.textContent = lbl;
            b.addEventListener("click", function() {{
              activeTarget = {{ kind: "chest", index: idx }};
              renderPicker();
            }});
            spotsEl.appendChild(b);
          }})(foundIdx, kw.label);
        }}
      }}
    }}

    // Item icon buttons
    gridEl.innerHTML = "";
    for (var i = 0; i < PICKER_ITEMS.length; i++) {{
      (function(itemName) {{
        var b = document.createElement("button");
        b.type = "button";
        var isSet = existing.indexOf(itemName) !== -1;
        b.className = "alttpr-pick-btn" + (isSet ? " active" : "");
        b.title = itemName;
        var img = document.createElement("img");
        img.src = iconForName(itemName);
        img.alt = itemName;
        b.appendChild(img);
        b.addEventListener("click", function() {{
          var curObj = getTargetObj(activeTarget);
          if (!curObj) return;
          var list = (curObj.content || "").split(",").map(function(s) {{ return s.trim(); }}).filter(Boolean);
          var pos = list.indexOf(itemName);
          if (pos >= 0) {{
            list.splice(pos, 1);
          }} else {{
            list.push(itemName);
          }}
          curObj.content = list.join(", ");
          syncTaggedMapIcons();
          closePicker();
        }});
        gridEl.appendChild(b);
      }})(PICKER_ITEMS[i]);
    }}
  }}

  function openPicker(target) {{
    activeTarget = target;
    if (!getTargetObj(activeTarget)) return;
    renderPicker();
    backdrop.classList.add("open");
  }}

  function closePicker() {{
    backdrop.classList.remove("open");
    activeTarget = null;
  }}

  function updateTagBtnUI() {{
    if (!tagBtn) return;
    tagBtn.classList.toggle("active", tagMode);
    tagBtn.textContent = tagMode ? "{tag_on}" : "{tag_off}";
  }}

  if (tagBtn) {{
    tagBtn.addEventListener("click", function(ev) {{
      ev.stopPropagation();
      tagMode = !tagMode;
      updateTagBtnUI();
    }});
  }}
  if (clearBtn) {{
    clearBtn.addEventListener("click", function() {{
      var obj = getTargetObj(activeTarget);
      if (obj) {{
        obj.content = "";
        syncTaggedMapIcons();
      }}
      closePicker();
    }});
  }}
  if (closeBtn) closeBtn.addEventListener("click", closePicker);
  if (backdrop) {{
    backdrop.addEventListener("click", function(ev) {{
      if (ev.target === backdrop) closePicker();
    }});
  }}

  // Intercept single taps on map when Tag Mode is ON (with generous touch hit-assist)
  document.addEventListener("click", function(ev) {{
    if (suppressNextClick) {{
      suppressNextClick = false;
      ev.preventDefault();
      ev.stopPropagation();
      return;
    }}
    if (!tagMode) return;
    if (backdrop.contains(ev.target) || (tagBtn && tagBtn.contains(ev.target))) return;
    var mapEl = document.getElementById("map");
    if (!mapEl || !mapEl.contains(ev.target)) return;
    var target = findTargetFromElement(ev.target) || findNearestMapTarget(ev.clientX, ev.clientY, 28);
    if (target) {{
      ev.preventDefault();
      ev.stopPropagation();
      openPicker(target);
    }}
  }}, true);

  // Touch long-press (~420ms) opens the item picker on Android & iOS without accidental chest clicks
  document.addEventListener("touchstart", function(ev) {{
    if (!ev.touches || ev.touches.length !== 1) return;
    var mapEl = document.getElementById("map");
    if (!mapEl || !mapEl.contains(ev.target)) return;
    var touch = ev.touches[0];
    touchStartX = touch.clientX;
    touchStartY = touch.clientY;
    var target = findTargetFromElement(ev.target) || findNearestMapTarget(touch.clientX, touch.clientY, 22);
    if (!target) return;
    clearTimeout(longPressTimer);
    longPressTimer = setTimeout(function() {{
      longPressTimer = null;
      suppressNextClick = true;
      if (navigator.vibrate) try {{ navigator.vibrate(25); }} catch (e) {{}}
      openPicker(target);
    }}, 420);
  }}, {{ passive: true }});

  document.addEventListener("touchmove", function(ev) {{
    if (!longPressTimer || !ev.touches || !ev.touches.length) return;
    var t = ev.touches[0];
    if (Math.hypot(t.clientX - touchStartX, t.clientY - touchStartY) > 12) {{
      clearTimeout(longPressTimer);
      longPressTimer = null;
    }}
  }}, {{ passive: true }});

  document.addEventListener("touchend", function() {{
    if (longPressTimer) {{
      clearTimeout(longPressTimer);
      longPressTimer = null;
    }}
  }}, {{ passive: true }});

  function wrapFn(name) {{
    var orig = window[name];
    if (typeof orig !== "function" || orig._alttprWrapped) return;
    var wrapped = function() {{
      var res = orig.apply(this, arguments);
      syncTaggedMapIcons();
      return res;
    }};
    wrapped._alttprWrapped = true;
    window[name] = wrapped;
  }}

  function installHooks() {{
    wrapFn("toggle");
    wrapFn("toggle_bomb_floor");
    wrapFn("rightClickLocation");
    wrapFn("rightClickDungeon");
    wrapFn("toggle_chest");
    syncTaggedMapIcons();
  }}

  window.addEventListener("load", installHooks);
  setInterval(function() {{
    installHooks();
    syncTaggedMapIcons();
  }}, 400);
}})();
</script>
"""
    if "</body>" in html and "alttpr-awake-btn" not in html:
        html = html.replace("</body>", keep_awake_snippet + "\n</body>", 1)
    return html
