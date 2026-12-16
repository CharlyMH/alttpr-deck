#!/usr/bin/env python3
"""Automatically install ALTTPR Deck Steam Gaming Mode artwork (grid/hero/logo/icon).

Reads Steam's binary shortcuts.vdf in read-only mode to discover the Non-Steam
shortcut AppID for ALTTPR Deck, then copies the Steam artwork files into
~/.local/share/Steam/userdata/<id>/config/grid/.
"""

from __future__ import annotations

import os
import shutil
import struct
import sys
import zlib
from pathlib import Path
from typing import Any


def parse_binary_vdf(data: bytes) -> dict[str, Any]:
    """Parse Steam's binary VDF format (shortcuts.vdf)."""
    pos = 0
    length = len(data)

    def read_cstr() -> str:
        nonlocal pos
        end = data.index(b"\x00", pos)
        text = data[pos:end].decode("utf-8", errors="replace")
        pos = end + 1
        return text

    def read_map() -> dict[str, Any]:
        nonlocal pos
        out: dict[str, Any] = {}
        while pos < length:
            tag = data[pos]
            pos += 1
            if tag == 0x08:  # End of map
                break
            key = read_cstr()
            if tag == 0x00:
                out[key] = read_map()
            elif tag == 0x01:
                out[key] = read_cstr()
            elif tag == 0x02:
                out[key] = struct.unpack_from("<i", data, pos)[0]
                pos += 4
            else:
                raise ValueError(f"Unsupported VDF tag 0x{tag:02x} at offset {pos - 1}")
        return out

    return read_map()


def find_alttpr_shortcut_appids(vdf_path: Path) -> list[tuple[int, str]]:
    """Return list of (unsigned_appid, app_name) matching ALTTPR Deck in shortcuts.vdf."""
    if not vdf_path.exists():
        return []
    try:
        parsed = parse_binary_vdf(vdf_path.read_bytes())
    except Exception:
        return []

    shortcuts = parsed.get("shortcuts") or parsed.get("Shortcuts") or {}
    if not isinstance(shortcuts, dict):
        return []

    matches: list[tuple[int, str]] = []
    for entry in shortcuts.values():
        if not isinstance(entry, dict):
            continue
        lower_map = {k.lower(): v for k, v in entry.items()}
        app_name = str(lower_map.get("appname", ""))
        exe = str(lower_map.get("exe", ""))
        start_dir = str(lower_map.get("startdir", ""))
        haystack = f"{app_name} {exe} {start_dir}".lower()
        if "alttpr" not in haystack:
            continue

        raw_appid = lower_map.get("appid")
        if isinstance(raw_appid, int):
            appid = raw_appid & 0xFFFFFFFF
        else:
            crc = zlib.crc32((exe + app_name).encode("utf-8"))
            appid = (crc | 0x80000000) & 0xFFFFFFFF
        matches.append((appid, app_name or "ALTTPR Deck"))

    return matches


def install_artwork_to_steam(artwork_dir: Path, home_dir: Path | None = None) -> list[str]:
    """Copy Steam artwork into every matching Steam userdata grid directory."""
    home = home_dir or Path.home()
    candidates = [
        home / ".local" / "share" / "Steam" / "userdata",
        home / ".steam" / "steam" / "userdata",
        home / ".steam" / "root" / "userdata",
    ]
    if sys.platform.startswith("win") or home_dir is None:
        pf86 = os.environ.get("PROGRAMFILES(X86)", r"C:\Program Files (x86)")
        pf = os.environ.get("PROGRAMFILES", r"C:\Program Files")
        candidates.extend(
            [
                Path(pf86) / "Steam" / "userdata",
                Path(pf) / "Steam" / "userdata",
            ]
        )

    asset_map = {
        "{appid}p.png": artwork_dir / "capsule_vertical.png",
        "{appid}.png": artwork_dir / "capsule_wide.png",
        "{appid}_hero.png": artwork_dir / "hero.png",
        "{appid}_logo.png": artwork_dir / "logo.png",
        "{appid}_icon.png": artwork_dir / "icon.png",
    }
    available = {tpl: src for tpl, src in asset_map.items() if src.exists()}
    if not available:
        return []

    installed_summary: list[str] = []
    seen_user_dirs: set[Path] = set()

    for userdata_root in candidates:
        if not userdata_root.exists():
            continue
        for user_dir in sorted(userdata_root.iterdir()):
            if not user_dir.is_dir() or not user_dir.name.isdigit():
                continue
            resolved = user_dir.resolve()
            if resolved in seen_user_dirs:
                continue
            seen_user_dirs.add(resolved)

            vdf_path = resolved / "config" / "shortcuts.vdf"
            matches = find_alttpr_shortcut_appids(vdf_path)
            if not matches:
                continue

            grid_dir = resolved / "config" / "grid"
            grid_dir.mkdir(parents=True, exist_ok=True)
            for appid, app_name in matches:
                for tpl, src in available.items():
                    dst = grid_dir / tpl.format(appid=appid)
                    shutil.copy2(src, dst)
                installed_summary.append(
                    f"Steam user {user_dir.name} ({app_name}, AppID {appid}) -> {grid_dir}"
                )

    return installed_summary


def main() -> int:
    app_dir = Path(__file__).resolve().parent.parent
    artwork_dir = app_dir / "assets" / "steam"
    if not artwork_dir.exists():
        print(f"No artwork directory found at {artwork_dir}")
        return 0

    results = install_artwork_to_steam(artwork_dir)
    if results:
        for line in results:
            print(f"==> Steam artwork installed: {line}")
    else:
        print(
            "==> Steam artwork ready in assets/steam/ (add ALTTPR Deck to Steam as a Non-Steam Game, then re-run setup-steamdeck.sh to apply artwork automatically)."
        )
    return 0


if __name__ == "__main__":
    sys.exit(main())
