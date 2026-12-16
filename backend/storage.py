"""Persistent storage for seed history and user presets."""

from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from pydantic import BaseModel, Field

from .config import AppPaths


class SeedRecord(BaseModel):
    """Metadata for a generated or imported ALTTPR seed."""

    id: str
    name: str
    created_at: str = Field(
        default_factory=lambda: datetime.now(timezone.utc).isoformat()
    )
    source: str = "online"  # online, offline, hash, daily
    hash_id: str = ""
    permalink: str = ""
    file_select_code: list[str] = Field(default_factory=list)
    rom_path: str
    spoiler_path: str = ""
    preset: str = "custom"
    settings: dict[str, Any] = Field(default_factory=dict)
    cosmetics: dict[str, Any] = Field(default_factory=dict)
    tracker_params: dict[str, Any] = Field(default_factory=dict)


class UserPreset(BaseModel):
    """Custom preset saved by the user."""

    id: str
    name: str
    description: str = ""
    settings: dict[str, Any]


def load_history(paths: AppPaths) -> list[SeedRecord]:
    paths.ensure_dirs()
    if not paths.history_file.exists():
        return []
    try:
        raw = json.loads(paths.history_file.read_text(encoding="utf-8"))
        return [SeedRecord.model_validate(item) for item in raw]
    except Exception:
        return []


def save_history(paths: AppPaths, records: list[SeedRecord]) -> None:
    paths.ensure_dirs()
    paths.history_file.write_text(
        json.dumps([r.model_dump() for r in records], indent=2, ensure_ascii=False),
        encoding="utf-8",
    )


def add_history_record(paths: AppPaths, record: SeedRecord, max_items: int = 100) -> list[SeedRecord]:
    records = load_history(paths)
    records = [r for r in records if r.id != record.id]
    records.insert(0, record)
    records = records[:max_items]
    save_history(paths, records)
    return records


def delete_history_record(paths: AppPaths, seed_id: str, delete_files: bool = False) -> list[SeedRecord]:
    records = load_history(paths)
    kept: list[SeedRecord] = []
    for rec in records:
        if rec.id == seed_id:
            if delete_files:
                for file_str in (rec.rom_path, rec.spoiler_path):
                    if file_str:
                        p = Path(file_str)
                        if p.exists():
                            p.unlink(missing_ok=True)
            continue
        kept.append(rec)
    save_history(paths, kept)
    return kept


def load_user_presets(paths: AppPaths) -> list[UserPreset]:
    paths.ensure_dirs()
    if not paths.presets_file.exists():
        return []
    try:
        raw = json.loads(paths.presets_file.read_text(encoding="utf-8"))
        return [UserPreset.model_validate(item) for item in raw]
    except Exception:
        return []


def save_user_presets(paths: AppPaths, presets: list[UserPreset]) -> None:
    paths.ensure_dirs()
    paths.presets_file.write_text(
        json.dumps([p.model_dump() for p in presets], indent=2, ensure_ascii=False),
        encoding="utf-8",
    )


def upsert_user_preset(paths: AppPaths, preset: UserPreset) -> list[UserPreset]:
    presets = [p for p in load_user_presets(paths) if p.id != preset.id]
    presets.append(preset)
    save_user_presets(paths, presets)
    return presets


def delete_user_preset(paths: AppPaths, preset_id: str) -> list[UserPreset]:
    presets = [p for p in load_user_presets(paths) if p.id != preset_id]
    save_user_presets(paths, presets)
    return presets
