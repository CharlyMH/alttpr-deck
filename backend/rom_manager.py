"""Vanilla ROM discovery/validation and ALTTPR BPS + cosmetics ROM patching."""

from __future__ import annotations

import hashlib
import io
from pathlib import Path
from typing import Any

import bps.apply
from pyz3r.rom import Rom

from .config import (
    AppPaths,
    CosmeticsConfig,
    SMC_HEADER_SIZE,
    VANILLA_JP10_MD5,
    VANILLA_JP10_SIZE,
)
from .i18n import tr


class RomValidationError(ValueError):
    """Raised when a base ROM is missing or does not match JP 1.0."""


def _md5_bytes(data: bytes) -> str:
    return hashlib.md5(data).hexdigest()


def inspect_rom_file(path: Path) -> dict[str, Any]:
    """Check whether a file is a valid ALTTP JP 1.0 ROM (headered or unheadered)."""
    if not path.exists() or not path.is_file():
        return {"valid": False, "path": str(path), "reason": "file_not_found"}

    raw = path.read_bytes()
    size = len(raw)
    headered = False
    payload = raw

    if size == VANILLA_JP10_SIZE + SMC_HEADER_SIZE:
        headered = True
        payload = raw[SMC_HEADER_SIZE:]
    elif size != VANILLA_JP10_SIZE:
        return {
            "valid": False,
            "path": str(path),
            "size": size,
            "reason": f"unexpected_size ({size} bytes; expected {VANILLA_JP10_SIZE} or {VANILLA_JP10_SIZE + SMC_HEADER_SIZE})",
        }

    digest = _md5_bytes(payload)
    if digest != VANILLA_JP10_MD5:
        return {
            "valid": False,
            "path": str(path),
            "size": size,
            "md5": digest,
            "reason": f"md5_mismatch (got {digest}, expected {VANILLA_JP10_MD5} JP 1.0)",
        }

    return {
        "valid": True,
        "path": str(path),
        "size": size,
        "headered": headered,
        "md5": digest,
    }


def ensure_clean_unheadered_rom(source: Path, dest_dir: Path) -> Path:
    """Validate source JP 1.0 ROM and return path to clean unheadered copy."""
    info = inspect_rom_file(source)
    if not info["valid"]:
        raise RomValidationError(f"Invalid base ROM {source}: {info['reason']}")

    if not info.get("headered"):
        return source

    dest_dir.mkdir(parents=True, exist_ok=True)
    clean_path = dest_dir / "alttp_jp10_unheadered.sfc"
    raw = source.read_bytes()
    clean_path.write_bytes(raw[SMC_HEADER_SIZE:])
    return clean_path


def find_base_rom(paths: AppPaths, configured_path: str = "", lang: str = "en") -> dict[str, Any]:
    """Locate and validate the vanilla JP 1.0 ROM."""
    candidates: list[Path] = []
    if configured_path:
        candidates.append(Path(configured_path).expanduser())

    search_dirs = [
        paths.base_rom_dir,
        Path.home() / "Emulation" / "roms" / "snes",
    ]
    for directory in search_dirs:
        if directory.exists():
            for ext in ("*.sfc", "*.smc", "*.SFC", "*.SMC"):
                candidates.extend(sorted(directory.glob(ext)))

    seen: set[Path] = set()
    for candidate in candidates:
        resolved = candidate.resolve()
        if resolved in seen:
            continue
        seen.add(resolved)
        # Skip already-generated randomizer ROMs
        if "alttpr" in resolved.name.lower() and resolved.parent.name == "alttpr":
            continue
        info = inspect_rom_file(resolved)
        if info["valid"]:
            return info

    return {
        "valid": False,
        "path": configured_path,
        "reason": tr(lang, "base_rom_not_found"),
    }


def apply_online_seed_patch(
    base_rom_path: Path,
    bps_patch: bytes,
    seed_data: dict[str, Any],
    output_path: Path,
    cosmetics: CosmeticsConfig,
    sprite_bytes: bytes | None = None,
    dest_clean_dir: Path | None = None,
) -> Path:
    """Apply ALTTPR base BPS patch, seed dict patches, cosmetics, and checksum."""
    clean_base = ensure_clean_unheadered_rom(
        base_rom_path,
        dest_clean_dir or output_path.parent,
    )

    rom = Rom(str(clean_base))
    rom.apply_bps_patch(patch=bps_patch)

    size_mb = int(seed_data.get("size", 2))
    if size_mb > 2:
        rom.expand(newlenmb=size_mb)

    rom.apply_dict_patches(patches=seed_data["patch"])
    apply_cosmetics_to_rom(rom, cosmetics, sprite_bytes=sprite_bytes)

    output_path.parent.mkdir(parents=True, exist_ok=True)
    rom.write_to_file(str(output_path))
    return output_path


def apply_cosmetics_to_rom(
    rom: Rom,
    cosmetics: CosmeticsConfig,
    sprite_bytes: bytes | None = None,
) -> None:
    """Apply all supported ALTTPR cosmetic patches and recompute SNES checksum."""
    rom.heart_speed(cosmetics.heart_speed)
    rom.heart_color(cosmetics.heart_color)
    rom.menu_speed(cosmetics.menu_speed)
    rom.quickswap(cosmetics.quickswap)
    rom.reduce_flashing(cosmetics.reduce_flashing)

    if sprite_bytes and cosmetics.sprite and cosmetics.sprite != "Link":
        rom.sprite(zspr=bytearray(sprite_bytes))

    rom.music(music=cosmetics.music)
    rom.msu1_resume(enable=cosmetics.msu1_resume)
    rom.checksum()


def apply_cosmetics_to_file(
    rom_path: Path,
    cosmetics: CosmeticsConfig,
    sprite_bytes: bytes | None = None,
) -> Path:
    """Apply cosmetic patches in-place to an already-randomized ROM file (e.g. offline)."""
    rom = Rom(str(rom_path))
    apply_cosmetics_to_rom(rom, cosmetics, sprite_bytes=sprite_bytes)
    rom.write_to_file(str(rom_path))
    return rom_path


def verify_bps_patch_applies(base_bytes: bytes, bps_patch: bytes) -> bytes:
    """Low-level helper to apply a BPS patch in memory and return output bytes."""
    patch_io = io.BytesIO(bps_patch)
    src_io = io.BytesIO(base_bytes)
    dst_io = io.BytesIO()
    bps.apply.apply_to_files(patch_io, src_io, dst_io)
    return dst_io.getvalue()
