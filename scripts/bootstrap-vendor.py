#!/usr/bin/env python3
"""Bootstrap third-party runtime dependencies for a fresh ALTTPR Deck clone.

Downloads (only if missing, unless --force is passed):
  1. SNI (alttpo/sni) headless Linux amd64 binary -> vendor/sni/
  2. ALTTPR Community Tracker (bigdunka/alttptracker) -> vendor/alttptracker/
  3. ALttPDoorRandomizer (aerinon/ALttPDoorRandomizer) -> vendor/ALttPDoorRandomizer/
  4. Libretro bsnes_mercury_balanced SNES core -> vendor/cores/
  5. Prebuilt Electron Linux x64 runtime -> electron/node_modules/electron/dist/

Uses Python 3 standard library only so it runs directly on SteamOS without
requiring Node.js, npm, jq, or root/pacman packages.
"""

from __future__ import annotations

import argparse
import io
import json
import os
import shutil
import stat
import sys
import tarfile
import urllib.request
import zipfile
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

GITHUB_API = "https://api.github.com"
USER_AGENT = "alttpr-deck-bootstrap"

OFFLINE_REPO = "aerinon/ALttPDoorRandomizer"
TRACKER_REPO = "bigdunka/alttptracker"
SNI_REPO = "alttpo/sni"
CORE_URL_LINUX = "https://buildbot.libretro.com/nightly/linux/x86_64/latest/bsnes_mercury_balanced_libretro.so.zip"
CORE_URL_WINDOWS = "https://buildbot.libretro.com/nightly/windows/x86_64/latest/bsnes_mercury_balanced_libretro.dll.zip"
DEFAULT_ELECTRON_VERSION = "35.7.5"


def is_windows() -> bool:
    return sys.platform.startswith("win")


def _http_get(url: str, timeout: int = 90) -> bytes:
    req = urllib.request.Request(
        url,
        headers={
            "User-Agent": USER_AGENT,
            "Accept": "application/vnd.github+json",
        },
    )
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return resp.read()


def _http_get_json(url: str, timeout: int = 30) -> Any:
    return json.loads(_http_get(url, timeout=timeout).decode("utf-8"))


def _extract_zip_preserving_mode(zip_bytes: bytes, dest_dir: Path) -> None:
    """Extract a ZIP archive preserving Unix executable bits and symlinks."""
    dest_dir.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(io.BytesIO(zip_bytes)) as zf:
        for info in zf.infolist():
            target = dest_dir / info.filename
            # Prevent path traversal
            if not str(target.resolve()).startswith(str(dest_dir.resolve())):
                raise RuntimeError(f"Unsafe zip entry: {info.filename}")

            unix_mode = info.external_attr >> 16
            if info.is_dir():
                target.mkdir(parents=True, exist_ok=True)
                continue

            target.parent.mkdir(parents=True, exist_ok=True)
            if not is_windows() and stat.S_ISLNK(unix_mode):
                link_target = zf.read(info).decode("utf-8")
                if target.exists() or target.is_symlink():
                    target.unlink()
                os.symlink(link_target, target)
            else:
                with zf.open(info, "r") as src, open(target, "wb") as dst:
                    shutil.copyfileobj(src, dst)
                if unix_mode and not is_windows():
                    os.chmod(target, stat.S_IMODE(unix_mode))


def _github_default_branch_head(repo: str) -> dict[str, str]:
    repo_info = _http_get_json(f"{GITHUB_API}/repos/{repo}")
    branch = repo_info.get("default_branch", "main")
    commit = _http_get_json(f"{GITHUB_API}/repos/{repo}/commits/{branch}")
    sha = commit["sha"]
    return {
        "branch": branch,
        "sha": sha,
        "short_sha": sha[:8],
        "zip_url": f"https://github.com/{repo}/archive/refs/heads/{branch}.zip",
    }


def _download_github_repo(repo: str, dest_dir: Path) -> dict[str, str]:
    head = _github_default_branch_head(repo)
    raw_zip = _http_get(head["zip_url"], timeout=120)
    tmp_dir = dest_dir.parent / f".tmp_{dest_dir.name}"
    if tmp_dir.exists():
        shutil.rmtree(tmp_dir)
    _extract_zip_preserving_mode(raw_zip, tmp_dir)
    subdirs = [p for p in tmp_dir.iterdir() if p.is_dir()]
    extracted_root = subdirs[0] if len(subdirs) == 1 else tmp_dir
    if dest_dir.exists():
        shutil.rmtree(dest_dir)
    shutil.move(str(extracted_root), str(dest_dir))
    if tmp_dir.exists():
        shutil.rmtree(tmp_dir, ignore_errors=True)
    return head


def read_pinned_electron_version(project_root: Path) -> str:
    lock_file = project_root / "electron" / "package-lock.json"
    if lock_file.exists():
        try:
            data = json.loads(lock_file.read_text(encoding="utf-8"))
            ver = data.get("packages", {}).get("node_modules/electron", {}).get("version")
            if isinstance(ver, str) and ver.strip():
                return ver.strip()
        except Exception:
            pass
    return DEFAULT_ELECTRON_VERSION


def select_sni_asset(assets: list[dict[str, Any]], windows: bool | None = None) -> dict[str, Any] | None:
    """Pick the right SNI release archive for the current OS."""
    use_win = is_windows() if windows is None else windows
    if use_win:
        return next(
            (a for a in assets if "windows-amd64" in a["name"] and "notray" in a["name"] and a["name"].endswith(".zip")),
            None,
        ) or next(
            (a for a in assets if "windows-amd64" in a["name"] and a["name"].endswith(".zip")),
            None,
        )
    return next(
        (a for a in assets if "linux-amd64" in a["name"] and "notray" in a["name"] and a["name"].endswith(".tar.xz")),
        None,
    )


def bootstrap_sni(project_root: Path, force: bool = False) -> dict[str, Any] | None:
    sni_dir = project_root / "vendor" / "sni"
    bin_name = "sni.exe" if is_windows() else "sni"
    existing = [p for p in sni_dir.rglob(bin_name) if p.is_file()] if sni_dir.exists() else []
    if existing and not force:
        print(f"==> [SNI] Already present: {existing[0]}")
        return None

    print(f"==> [SNI] Fetching latest release from {SNI_REPO}...")
    rel = _http_get_json(f"{GITHUB_API}/repos/{SNI_REPO}/releases/latest")
    asset = select_sni_asset(rel.get("assets", []))
    if not asset:
        raise RuntimeError(f"Could not find a compatible SNI release archive in {SNI_REPO}.")

    raw = _http_get(asset["browser_download_url"], timeout=120)
    if sni_dir.exists():
        shutil.rmtree(sni_dir)
    sni_dir.mkdir(parents=True, exist_ok=True)
    if asset["name"].endswith(".zip"):
        _extract_zip_preserving_mode(raw, sni_dir)
    else:
        with tarfile.open(fileobj=io.BytesIO(raw), mode="r:xz") as tf:
            tf.extractall(sni_dir)

    if not is_windows():
        for bin_path in sni_dir.rglob("sni"):
            if bin_path.is_file():
                bin_path.chmod(0o755)

    print(f"==> [SNI] Installed {rel['tag_name']} ({asset['name']})")
    return {"tag": rel["tag_name"], "updated_at": datetime.now(timezone.utc).isoformat()}


def bootstrap_tracker(project_root: Path, force: bool = False) -> dict[str, Any] | None:
    tracker_dir = project_root / "vendor" / "alttptracker"
    if (tracker_dir / "tracker.html").exists() and not force:
        print(f"==> [Tracker] Already present: {tracker_dir}")
        return None

    print(f"==> [Tracker] Downloading {TRACKER_REPO}...")
    head = _download_github_repo(TRACKER_REPO, tracker_dir)
    (tracker_dir / "tracker.zip").unlink(missing_ok=True)
    print(f"==> [Tracker] Installed {head['short_sha']}")
    return {
        "sha": head["sha"],
        "short_sha": head["short_sha"],
        "updated_at": datetime.now(timezone.utc).isoformat(),
    }


def bootstrap_offline(project_root: Path, force: bool = False) -> dict[str, Any] | None:
    offline_dir = project_root / "vendor" / "ALttPDoorRandomizer"
    if (offline_dir / "DungeonRandomizer.py").exists() and not force:
        print(f"==> [Offline Engine] Already present: {offline_dir}")
        return None

    print(f"==> [Offline Engine] Downloading {OFFLINE_REPO}...")
    head = _download_github_repo(OFFLINE_REPO, offline_dir)
    print(f"==> [Offline Engine] Installed {head['short_sha']}")
    return {
        "sha": head["sha"],
        "short_sha": head["short_sha"],
        "updated_at": datetime.now(timezone.utc).isoformat(),
    }


def get_snes_core_target(windows: bool | None = None) -> tuple[str, str]:
    use_win = is_windows() if windows is None else windows
    if use_win:
        return "bsnes_mercury_balanced_libretro.dll", CORE_URL_WINDOWS
    return "bsnes_mercury_balanced_libretro.so", CORE_URL_LINUX


def bootstrap_snes_core(project_root: Path, force: bool = False) -> None:
    core_dir = project_root / "vendor" / "cores"
    core_name, core_url = get_snes_core_target()
    core_file = core_dir / core_name
    if core_file.exists() and not force:
        print(f"==> [SNES Core] Already present: {core_file}")
        return

    print(f"==> [SNES Core] Downloading {core_name} from Libretro Buildbot...")
    raw_zip = _http_get(core_url, timeout=120)
    core_dir.mkdir(parents=True, exist_ok=True)
    _extract_zip_preserving_mode(raw_zip, core_dir)
    if core_file.exists():
        if not is_windows():
            core_file.chmod(0o755)
        print(f"==> [SNES Core] Installed {core_file}")
    else:
        print("==> [SNES Core] Warning: core file not found after extraction.", file=sys.stderr)


def get_electron_download_target(version: str, windows: bool | None = None) -> tuple[str, str]:
    use_win = is_windows() if windows is None else windows
    if use_win:
        return "electron.exe", f"https://github.com/electron/electron/releases/download/v{version}/electron-v{version}-win32-x64.zip"
    return "electron", f"https://github.com/electron/electron/releases/download/v{version}/electron-v{version}-linux-x64.zip"


def bootstrap_electron(project_root: Path, force: bool = False) -> None:
    dist_dir = project_root / "electron" / "node_modules" / "electron" / "dist"
    ver = read_pinned_electron_version(project_root)
    bin_name, url = get_electron_download_target(ver)
    electron_bin = dist_dir / bin_name
    if electron_bin.exists() and not force:
        if not is_windows():
            electron_bin.chmod(0o755)
        print(f"==> [Electron] Already present: {electron_bin}")
        return

    platform_label = "Windows x64" if is_windows() else "Linux x64"
    print(f"==> [Electron] Downloading Electron v{ver} ({platform_label})...")
    raw_zip = _http_get(url, timeout=180)
    if dist_dir.exists():
        shutil.rmtree(dist_dir)
    _extract_zip_preserving_mode(raw_zip, dist_dir)
    if electron_bin.exists() and not is_windows():
        electron_bin.chmod(0o755)
    print(f"==> [Electron] Installed v{ver} at {electron_bin}")


def update_versions_manifest(project_root: Path, updates: dict[str, Any]) -> None:
    if not updates:
        return
    data_dir = project_root / "data"
    data_dir.mkdir(parents=True, exist_ok=True)
    vf = data_dir / "versions.json"
    current: dict[str, Any] = {}
    if vf.exists():
        try:
            current = json.loads(vf.read_text(encoding="utf-8"))
        except Exception:
            current = {}
    current.update(updates)
    vf.write_text(json.dumps(current, indent=2), encoding="utf-8")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Download third-party runtime assets for ALTTPR Deck.")
    parser.add_argument("--force", action="store_true", help="Re-download all components even if present.")
    parser.add_argument("--skip-electron", action="store_true", help="Skip downloading the Electron binary.")
    parser.add_argument("--skip-core", action="store_true", help="Skip downloading the bsnes_mercury core.")
    args = parser.parse_args(argv)

    project_root = Path(__file__).resolve().parent.parent
    (project_root / "vendor").mkdir(parents=True, exist_ok=True)

    version_updates: dict[str, Any] = {}
    sni_meta = bootstrap_sni(project_root, force=args.force)
    if sni_meta:
        version_updates["sni"] = sni_meta

    tracker_meta = bootstrap_tracker(project_root, force=args.force)
    if tracker_meta:
        version_updates["tracker"] = tracker_meta

    offline_meta = bootstrap_offline(project_root, force=args.force)
    if offline_meta:
        version_updates["offline"] = offline_meta

    if not args.skip_core:
        bootstrap_snes_core(project_root, force=args.force)

    if not args.skip_electron:
        bootstrap_electron(project_root, force=args.force)

    update_versions_manifest(project_root, version_updates)
    print("==> Bootstrap complete.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
