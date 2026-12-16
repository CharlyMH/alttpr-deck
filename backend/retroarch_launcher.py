"""RetroArch (Flatpak / EmuDeck & native) discovery, core selection, and launcher."""

from __future__ import annotations

import shutil
import subprocess
from pathlib import Path
from typing import Any

from .config import AppPaths, AppSettings
from .i18n import tr

# Priority order of SNES cores supporting RetroArch network READ_CORE_MEMORY / SNI
# bsnes_mercury_balanced is the official SNI-recommended core exposing full SET_MEMORY_MAPS.
PREFERRED_SNES_CORES = [
    "bsnes_mercury_balanced_libretro.so",
    "bsnes_mercury_accuracy_libretro.so",
    "snes9x_libretro.so",
    "bsnes_libretro.so",
    "bsnes_hd_beta_libretro.so",
    "snes9x2010_libretro.so",
    "mesen-s_libretro.so",
]

FLATPAK_RETROARCH_ID = "org.libretro.RetroArch"


def _has_flatpak_retroarch() -> bool:
    if not shutil.which("flatpak"):
        return False
    res = subprocess.run(
        ["flatpak", "info", FLATPAK_RETROARCH_ID],
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
        check=False,
    )
    return res.returncode == 0


def discover_cores() -> list[dict[str, str]]:
    """Find installed SNES Libretro cores (Flatpak EmuDeck first, then native)."""
    search_roots = [
        ("flatpak", Path.home() / ".var" / "app" / FLATPAK_RETROARCH_ID / "config" / "retroarch" / "cores"),
        ("native", Path.home() / ".config" / "retroarch" / "cores"),
        ("native", Path("/usr/lib/libretro")),
        ("native", Path("/usr/lib64/libretro")),
    ]
    found: list[dict[str, str]] = []
    seen: set[str] = set()

    for mode, root in search_roots:
        if not root.exists():
            continue
        for core_name in PREFERRED_SNES_CORES:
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


def detect_retroarch_environment(settings: AppSettings) -> dict[str, Any]:
    """Inspect RetroArch installation and select best core."""
    flatpak_available = _has_flatpak_retroarch()
    native_bin = shutil.which("retroarch") or ""
    cores = discover_cores()

    mode = settings.retroarch_mode
    if mode == "auto":
        if flatpak_available:
            mode = "flatpak"
        elif native_bin:
            mode = "native"
        else:
            mode = "missing"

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
    """Create a minimal RetroArch --appendconfig enabling UDP network commands for SNI."""
    paths.ensure_dirs()
    # Place inside Flatpak RetroArch config dir when it exists so Flatpak can always read it
    flatpak_cfg_dir = Path.home() / ".var" / "app" / FLATPAK_RETROARCH_ID / "config" / "retroarch"
    if flatpak_cfg_dir.exists():
        cfg_path = flatpak_cfg_dir / "alttpr_deck_netcmd.cfg"
    else:
        cfg_path = paths.tmp_dir / "alttpr_deck_netcmd.cfg"

    cfg_path.write_text(
        f'network_cmd_enable = "true"\nnetwork_cmd_port = "{udp_port}"\n',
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
        env_info = detect_retroarch_environment(settings)
        return {
            **env_info,
            "game_running": self.is_running(),
            "current_rom": self._current_rom if self.is_running() else "",
            "pid": self._proc.pid if self.is_running() and self._proc else None,
        }

    def build_launch_command(self, rom_path: Path, settings: AppSettings) -> list[str]:
        env_info = detect_retroarch_environment(settings)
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
