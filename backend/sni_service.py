"""Lifecycle management and diagnostics for the SNI (Super Nintendo Interface) bridge."""

from __future__ import annotations

import asyncio
import json
import os
import socket
import subprocess
import sys
from pathlib import Path
from typing import Any

import websockets

from .config import AppPaths, AppSettings
from .i18n import tr


def find_sni_binary(paths: AppPaths) -> Path | None:
    """Locate the extracted SNI executable under vendor/sni (Linux/macOS or Windows)."""
    if not paths.sni_dir.exists():
        return None
    is_win = sys.platform.startswith("win")
    target_names = ("sni.exe",) if is_win else ("sni",)
    for name in target_names:
        for candidate in sorted(paths.sni_dir.rglob(name)):
            if candidate.is_file() and (is_win or os.access(candidate, os.X_OK)):
                return candidate
        for candidate in sorted(paths.sni_dir.rglob(name)):
            if candidate.is_file():
                if not is_win:
                    candidate.chmod(0o755)
                return candidate
    return None


def _port_open(host: str, port: int, timeout: float = 0.5) -> bool:
    try:
        with socket.create_connection((host, port), timeout=timeout):
            return True
    except OSError:
        return False


class SniService:
    """Manages a headless SNI process exposing RetroArch RAM over LAN WebSockets."""

    def __init__(self, paths: AppPaths) -> None:
        self.paths = paths
        self._proc: subprocess.Popen[bytes] | None = None
        self._ws_port: int = 23074
        self._legacy_port: int = 0
        self._udp_port: int = 55355
        self._last_error: str = ""

    def is_running(self) -> bool:
        if self._proc is not None and self._proc.poll() is None:
            return True
        return _port_open("127.0.0.1", self._ws_port)

    def start(self, settings: AppSettings) -> dict[str, Any]:
        self._ws_port = settings.sni_ws_port
        self._legacy_port = settings.sni_legacy_port
        self._udp_port = settings.retroarch_udp_port

        if self.is_running():
            return self.status()

        binary = find_sni_binary(self.paths)
        if not binary:
            self._last_error = tr(settings.ui_language, "sni_binary_missing", path=self.paths.sni_dir)
            return self.status()

        xdg_dir = self.paths.data_dir / "sni_xdg"
        (xdg_dir / "sni").mkdir(parents=True, exist_ok=True)
        # Clear stale lockfile if previous instance died unexpectedly
        lock_file = xdg_dir / "sni" / "sni.lock"
        if lock_file.exists():
            lock_file.unlink(missing_ok=True)

        env = os.environ.copy()
        env["XDG_CONFIG_HOME"] = str(xdg_dir)
        if sys.platform.startswith("win"):
            env["LOCALAPPDATA"] = str(xdg_dir)
            env["APPDATA"] = str(xdg_dir)
        listen_addrs = [f"0.0.0.0:{self._ws_port}"]
        if self._legacy_port and self._legacy_port != self._ws_port and not _port_open("127.0.0.1", self._legacy_port):
            listen_addrs.append(f"0.0.0.0:{self._legacy_port}")
        env["SNI_USB2SNES_LISTEN_ADDRS"] = ",".join(listen_addrs)
        env["SNI_RETROARCH_HOSTS"] = f"127.0.0.1:{self._udp_port}"
        env["SNI_FXPAKPRO_DISABLE"] = "1"
        env["SNI_RETROARCH_DISABLE"] = "0"

        log_path = self.paths.data_dir / "sni_stdout.log"
        log_file = open(log_path, "ab")
        popen_kwargs: dict[str, Any] = {
            "env": env,
            "stdout": log_file,
            "stderr": subprocess.STDOUT,
            "cwd": str(binary.parent),
        }
        if sys.platform.startswith("win") and hasattr(subprocess, "CREATE_NO_WINDOW"):
            popen_kwargs["creationflags"] = subprocess.CREATE_NO_WINDOW
        try:
            self._proc = subprocess.Popen([str(binary)], **popen_kwargs)
            self._last_error = ""
        except Exception as exc:
            log_file.close()
            self._last_error = str(exc)
            self._proc = None

        return self.status()

    def stop(self) -> dict[str, Any]:
        if self._proc is not None and self._proc.poll() is None:
            self._proc.terminate()
            try:
                self._proc.wait(timeout=3)
            except subprocess.TimeoutExpired:
                self._proc.kill()
        self._proc = None
        return self.status()

    def status(self) -> dict[str, Any]:
        binary = find_sni_binary(self.paths)
        managed_alive = self._proc is not None and self._proc.poll() is None
        ws_reachable = _port_open("127.0.0.1", self._ws_port)
        return {
            "installed": binary is not None,
            "binary_path": str(binary) if binary else "",
            "running": managed_alive or ws_reachable,
            "managed_pid": self._proc.pid if managed_alive and self._proc else None,
            "ws_port": self._ws_port,
            "legacy_port": self._legacy_port,
            "retroarch_udp_port": self._udp_port,
            "ws_reachable": ws_reachable,
            "last_error": self._last_error,
        }

    async def query_devices(self) -> list[str]:
        """Ask SNI's USB2SNES WebSocket for currently detected RetroArch/SNES devices."""
        if not _port_open("127.0.0.1", self._ws_port):
            return []
        try:
            async with websockets.connect(
                f"ws://127.0.0.1:{self._ws_port}",
                open_timeout=2,
                close_timeout=1,
            ) as ws:
                await ws.send(json.dumps({"Opcode": "DeviceList", "Space": "SNES"}))
                raw = await asyncio.wait_for(ws.recv(), timeout=2)
                data = json.loads(raw)
                results = data.get("Results", [])
                return list(results) if isinstance(results, list) else []
        except Exception:
            return []
