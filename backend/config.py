"""Configuration, paths, and persistent user settings for ALTTPR Deck."""

from __future__ import annotations

import json
import os
import random
from pathlib import Path
from typing import Any

from pydantic import BaseModel, Field, field_validator

from .i18n import normalize_lang

PROJECT_ROOT = Path(__file__).resolve().parent.parent

# Canonical unheadered JP 1.0 ROM MD5 (Zelda no Densetsu: Kamigami no Triforce)
VANILLA_JP10_MD5 = "03a63945398191337e896e5771f77173"
VANILLA_JP10_SIZE = 1048576
SMC_HEADER_SIZE = 512

ALL_HEART_COLORS = ["red", "blue", "green", "yellow"]
ALL_HEART_SPEEDS = ["off", "quarter", "half", "normal", "double"]
ALL_MENU_SPEEDS = ["instant", "fast", "normal", "slow"]


def _default_data_dir() -> Path:
    env = os.environ.get("ALTTPR_DECK_DATA_DIR")
    if env:
        return Path(env).expanduser().resolve()
    return PROJECT_ROOT / "data"


def _default_roms_dir(data_dir: Path) -> Path:
    emudeck_snes = Path.home() / "Emulation" / "roms" / "snes"
    if emudeck_snes.exists():
        return emudeck_snes / "alttpr"
    return data_dir / "roms"


class AppPaths:
    """Resolved filesystem paths used by the application."""

    def __init__(self, data_dir: Path | None = None) -> None:
        self.project_root = PROJECT_ROOT
        self.data_dir = (data_dir or _default_data_dir()).expanduser().resolve()
        self.base_rom_dir = self.data_dir / "base_rom"
        self.roms_dir = _default_roms_dir(self.data_dir)
        self.sprites_cache_dir = self.data_dir / "sprites_cache"
        self.tmp_dir = self.data_dir / "tmp"
        self.history_file = self.data_dir / "history.json"
        self.presets_file = self.data_dir / "presets.json"
        self.settings_file = self.data_dir / "settings.json"

        self.vendor_dir = self.project_root / "vendor"
        self.sni_dir = self.vendor_dir / "sni"
        self.tracker_dir = self.vendor_dir / "alttptracker"
        self.offline_dir = self.vendor_dir / "ALttPDoorRandomizer"
        self.frontend_dir = self.project_root / "frontend"

    def ensure_dirs(self) -> None:
        for d in (
            self.data_dir,
            self.base_rom_dir,
            self.roms_dir,
            self.sprites_cache_dir,
            self.tmp_dir,
            self.vendor_dir,
        ):
            d.mkdir(parents=True, exist_ok=True)


class CosmeticsConfig(BaseModel):
    """ROM cosmetic preferences applied after seed generation."""

    sprite: str = "Link"
    heart_color: str = "red"  # red, blue, green, yellow
    heart_speed: str = "half"  # off, quarter, half, normal, double
    menu_speed: str = "normal"  # instant, fast, normal, slow
    quickswap: bool = True
    music: bool = True
    msu1_resume: bool = True
    reduce_flashing: bool = False
    shuffle_sfx: bool = False


class CosmeticFavorites(BaseModel):
    """User-starred cosmetic choices used when randomizing among favorites."""

    sprites: list[str] = Field(default_factory=lambda: ["Link"])
    heart_colors: list[str] = Field(default_factory=lambda: list(ALL_HEART_COLORS))
    heart_speeds: list[str] = Field(default_factory=lambda: ["off", "quarter", "half", "normal"])
    menu_speeds: list[str] = Field(default_factory=lambda: ["instant", "fast", "normal"])


class CosmeticsRandomizeConfig(BaseModel):
    """Per-field randomization mode for cosmetics: fixed | favorites | all."""

    sprite_mode: str = "fixed"
    heart_color_mode: str = "fixed"
    heart_speed_mode: str = "fixed"
    menu_speed_mode: str = "fixed"


def resolve_cosmetics(
    base: CosmeticsConfig,
    rand_cfg: CosmeticsRandomizeConfig | None,
    favorites: CosmeticFavorites | None,
    all_sprite_names: list[str] | None = None,
    rng: random.Random | None = None,
) -> CosmeticsConfig:
    """Resolve a concrete CosmeticsConfig for one seed, applying favorite/all randomization."""
    if not rand_cfg:
        return base.model_copy(deep=True)

    r = rng or random
    fav = favorites or CosmeticFavorites()
    resolved = base.model_copy(deep=True)

    if rand_cfg.sprite_mode == "favorites" and fav.sprites:
        resolved.sprite = r.choice(fav.sprites)
    elif rand_cfg.sprite_mode == "all" and all_sprite_names:
        resolved.sprite = r.choice(all_sprite_names)

    if rand_cfg.heart_color_mode == "favorites" and fav.heart_colors:
        valid = [c for c in fav.heart_colors if c in ALL_HEART_COLORS]
        if valid:
            resolved.heart_color = r.choice(valid)
    elif rand_cfg.heart_color_mode == "all":
        resolved.heart_color = r.choice(ALL_HEART_COLORS)

    if rand_cfg.heart_speed_mode == "favorites" and fav.heart_speeds:
        valid = [s for s in fav.heart_speeds if s in ALL_HEART_SPEEDS]
        if valid:
            resolved.heart_speed = r.choice(valid)
    elif rand_cfg.heart_speed_mode == "all":
        resolved.heart_speed = r.choice(ALL_HEART_SPEEDS)

    if rand_cfg.menu_speed_mode == "favorites" and fav.menu_speeds:
        valid = [m for m in fav.menu_speeds if m in ALL_MENU_SPEEDS]
        if valid:
            resolved.menu_speed = r.choice(valid)
    elif rand_cfg.menu_speed_mode == "all":
        resolved.menu_speed = r.choice(ALL_MENU_SPEEDS)

    return resolved


class AppSettings(BaseModel):
    """Persistent application-level configuration."""

    ui_language: str = "en"  # en, es
    base_rom_path: str = ""
    roms_output_dir: str = ""
    retroarch_mode: str = "auto"  # auto, flatpak, native
    retroarch_core: str = "auto"  # auto or explicit .so path / name
    retroarch_udp_port: int = 55355
    sni_ws_port: int = 23074
    sni_legacy_port: int = 0
    web_port: int = 8765
    auto_start_sni: bool = True
    prefer_offline: bool = False
    default_cosmetics: CosmeticsConfig = Field(default_factory=CosmeticsConfig)
    cosmetic_favorites: CosmeticFavorites = Field(default_factory=CosmeticFavorites)
    cosmetics_random: CosmeticsRandomizeConfig = Field(default_factory=CosmeticsRandomizeConfig)

    @field_validator("ui_language", mode="before")
    @classmethod
    def _validate_ui_language(cls, value: Any) -> str:
        return normalize_lang(str(value) if value is not None else None)


def load_app_settings(paths: AppPaths) -> AppSettings:
    paths.ensure_dirs()
    if paths.settings_file.exists():
        try:
            raw: dict[str, Any] = json.loads(paths.settings_file.read_text(encoding="utf-8"))
            return AppSettings.model_validate(raw)
        except Exception:
            pass
    settings = AppSettings(roms_output_dir=str(paths.roms_dir))
    save_app_settings(paths, settings)
    return settings


def save_app_settings(paths: AppPaths, settings: AppSettings) -> None:
    paths.ensure_dirs()
    paths.settings_file.write_text(
        settings.model_dump_json(indent=2),
        encoding="utf-8",
    )
