"""RetroArch (Flatpak / EmuDeck & native) discovery, core selection, and launcher."""

from __future__ import annotations

import os
import shutil
import subprocess
import sys
from pathlib import Path
from typing import Any

from .config import AppPaths, AppSettings
from .i18n import tr

# Priority order of SNES cores supporting RetroArch network READ_CORE_MEMORY / SNI
# bsnes_mercury_balanced is the official SNI-recommended core exposing full SET_MEMORY_MAPS.
PREFERRED_SNES_CORE_STEMS = [
    "bsnes_mercury_balanced_libretro",
    "bsnes_mercury_accuracy_libretro",
    "snes9x_libretro",
    "bsnes_libretro",
    "bsnes_hd_beta_libretro",
    "snes9x2010_libretro",
    "mesen-s_libretro",
]
PREFERRED_SNES_CORES = [f"{stem}.so" for stem in PREFERRED_SNES_CORE_STEMS]

FLATPAK_RETROARCH_ID = "org.libretro.RetroArch"


def _is_windows() -> bool:
    return sys.platform.startswith("win")


def _core_ext() -> str:
    return ".dll" if _is_windows() else ".so"


def _preferred_core_filenames() -> list[str]:
    ext = _core_ext()
    return [f"{stem}{ext}" for stem in PREFERRED_SNES_CORE_STEMS]


def _has_flatpak_retroarch() -> bool:
    if _is_windows() or not shutil.which("flatpak"):
        return False
    res = subprocess.run(
        ["flatpak", "info", FLATPAK_RETROARCH_ID],
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
        check=False,
    )
    return res.returncode == 0


def _find_native_retroarch() -> str:
    direct = shutil.which("retroarch") or (shutil.which("retroarch.exe") if _is_windows() else None)
    if direct:
        return direct
    if _is_windows():
        appdata = os.environ.get("APPDATA", "")
        localappdata = os.environ.get("LOCALAPPDATA", "")
        pf86 = os.environ.get("PROGRAMFILES(X86)", r"C:\Program Files (x86)")
        pf = os.environ.get("PROGRAMFILES", r"C:\Program Files")
        candidates = [
            Path(r"C:\RetroArch-Win64\retroarch.exe"),
            Path(pf86) / "Steam" / "steamapps" / "common" / "RetroArch" / "retroarch.exe",
            Path(pf) / "RetroArch" / "retroarch.exe",
            Path.home() / "RetroArch-Win64" / "retroarch.exe",
        ]
        if appdata:
            candidates.append(Path(appdata) / "RetroArch" / "retroarch.exe")
        if localappdata:
            candidates.append(Path(localappdata) / "RetroArch" / "retroarch.exe")
        for cand in candidates:
            if cand.exists() and cand.is_file():
                return str(cand)
    return ""


def discover_cores(paths: AppPaths | None = None, native_bin: str = "") -> list[dict[str, str]]:
    """Find installed SNES Libretro cores (Flatpak EmuDeck / native Linux / Windows)."""
    search_roots: list[tuple[str, Path]] = []
    if _is_windows():
        if native_bin:
            search_roots.append(("native", Path(native_bin).parent / "cores"))
        appdata = os.environ.get("APPDATA", "")
        pf86 = os.environ.get("PROGRAMFILES(X86)", r"C:\Program Files (x86)")
        search_roots.extend(
            [
                ("native", Path(r"C:\RetroArch-Win64\cores")),
                ("native", Path(pf86) / "Steam" / "steamapps" / "common" / "RetroArch" / "cores"),
                ("native", Path.home() / "RetroArch-Win64" / "cores"),
            ]
        )
        if appdata:
            search_roots.append(("native", Path(appdata) / "RetroArch" / "cores"))
        if paths is not None:
            search_roots.append(("native", paths.vendor_dir / "cores"))
    else:
        search_roots.extend(
            [
                ("flatpak", Path.home() / ".var" / "app" / FLATPAK_RETROARCH_ID / "config" / "retroarch" / "cores"),
                ("native", Path.home() / ".config" / "retroarch" / "cores"),
                ("native", Path("/usr/lib/libretro")),
                ("native", Path("/usr/lib64/libretro")),
            ]
        )
        if paths is not None:
            search_roots.append(("native", paths.vendor_dir / "cores"))

    found: list[dict[str, str]] = []
    seen: set[str] = set()
    preferred_names = _preferred_core_filenames()

    for mode, root in search_roots:
        if not root.exists():
            continue
        for core_name in preferred_names:
            candidate = root / core_name
            if candidate.exists() and str(candidate) not in seen:
                seen.add(str(candidate))
                found.append(
                    {
                        "name": core_name,
                        "path": str(candidate),
                        "mode": mode,
                        "sni_recommended": "yes" if ("bsnes_mercury" in core_name or "snes9x" in core_name) else "no",
                    }
                )
    return found


def detect_retroarch_environment(settings: AppSettings, paths: AppPaths | None = None) -> dict[str, Any]:
    """Inspect RetroArch installation and select best core."""
    flatpak_available = _has_flatpak_retroarch()
    native_bin = _find_native_retroarch()
    cores = discover_cores(paths=paths, native_bin=native_bin)

    mode = settings.retroarch_mode
    if mode == "auto":
        if flatpak_available:
            mode = "flatpak"
        elif native_bin:
            mode = "native"
        else:
            mode = "missing"
    elif _is_windows() and mode == "flatpak":
        mode = "native" if native_bin else "missing"

    selected_core = ""
    if settings.retroarch_core and settings.retroarch_core != "auto":
        selected_core = settings.retroarch_core
    else:
        mode_cores = [c for c in cores if c["mode"] == mode]
        if mode_cores:
            selected_core = mode_cores[0]["path"]
        elif cores:
            selected_core = cores[0]["path"]

    return {
        "mode": mode,
        "flatpak_available": flatpak_available,
        "native_available": bool(native_bin),
        "native_path": native_bin,
        "selected_core": selected_core,
        "available_cores": cores,
    }


def write_network_append_config(paths: AppPaths, udp_port: int = 55355) -> Path:
    """Create a minimal RetroArch --appendconfig enabling SNI UDP and disabling auto savestates."""
    paths.ensure_dirs()
    # Place inside Flatpak RetroArch config dir on Linux when it exists so Flatpak can always read it
    flatpak_cfg_dir = Path.home() / ".var" / "app" / FLATPAK_RETROARCH_ID / "config" / "retroarch"
    if not _is_windows() and flatpak_cfg_dir.exists():
        cfg_path = flatpak_cfg_dir / "alttpr_deck_netcmd.cfg"
    else:
        cfg_path = paths.tmp_dir / "alttpr_deck_netcmd.cfg"

    cfg_path.write_text(
        f'network_cmd_enable = "true"\n'
        f'network_cmd_port = "{udp_port}"\n'
        f'savestate_auto_load = "false"\n'
        f'savestate_auto_save = "false"\n',
        encoding="utf-8",
    )
    return cfg_path


class RetroArchLauncher:
    """Spawns and monitors RetroArch with SNI network commands enabled."""

    def __init__(self, paths: AppPaths) -> None:
        self.paths = paths
        self._proc: subprocess.Popen[bytes] | None = None
        self._current_rom: str = ""

    def is_running(self) -> bool:
        return self._proc is not None and self._proc.poll() is None

    def status(self, settings: AppSettings) -> dict[str, Any]:
        env_info = detect_retroarch_environment(settings, paths=self.paths)
        return {
            **env_info,
            "game_running": self.is_running(),
            "current_rom": self._current_rom if self.is_running() else "",
            "pid": self._proc.pid if self.is_running() and self._proc else None,
        }

    def build_launch_command(self, rom_path: Path, settings: AppSettings) -> list[str]:
        env_info = detect_retroarch_environment(settings, paths=self.paths)
        mode = env_info["mode"]
        core = env_info["selected_core"]

        if mode == "missing":
            raise RuntimeError(tr(settings.ui_language, "ra_missing"))
        if not core:
            raise RuntimeError(tr(settings.ui_language, "ra_no_core"))

        append_cfg = write_network_append_config(self.paths, udp_port=settings.retroarch_udp_port)

        if mode == "flatpak":
            return [
                "flatpak",
                "run",
                "--share=network",
                "--filesystem=host",
                FLATPAK_RETROARCH_ID,
                "-f",
                "-L",
                core,
                "--appendconfig",
                str(append_cfg),
                str(rom_path),
            ]

        return [
            env_info["native_path"] or "retroarch",
            "-f",
            "-L",
            core,
            "--appendconfig",
            str(append_cfg),
            str(rom_path),
        ]

    def launch(self, rom_path: Path, settings: AppSettings, force_restart: bool = False) -> dict[str, Any]:
        if not rom_path.exists():
            raise FileNotFoundError(tr(settings.ui_language, "ra_rom_missing", path=rom_path))

        if self.is_running():
            if not force_restart:
                return {
                    "launched": False,
                    "already_running": True,
                    "pid": self._proc.pid if self._proc else None,
                    "rom_path": self._current_rom,
                    "message": tr(settings.ui_language, "ra_already_running"),
                }
            self.stop()

        cmd = self.build_launch_command(rom_path, settings)
        self._proc = subprocess.Popen(cmd)
        self._current_rom = str(rom_path)
        return {
            "launched": True,
            "already_running": False,
            "pid": self._proc.pid,
            "command": cmd,
            "rom_path": str(rom_path),
        }

    def stop(self) -> None:
        if self._proc is not None and self._proc.poll() is None:
            self._proc.terminate()
            try:
                self._proc.wait(timeout=3)
            except subprocess.TimeoutExpired:
                self._proc.kill()
        self._proc = None
        self._current_rom = ""
