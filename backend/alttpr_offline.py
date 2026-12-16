"""Offline ALTTPR seed generation fallback powered by ALttPDoorRandomizer."""

from __future__ import annotations

import asyncio
import re
import sys
import time
from pathlib import Path
from typing import Any

from .alttpr_online import OnlineSeedOptions, derive_tracker_params
from .config import AppPaths
from .i18n import tr
from .rom_manager import ensure_clean_unheadered_rom

LOGIC_MAP = {
    "none": "noglitches",
    "overworld_glitches": "owglitches",
    "hybrid_major_glitches": "hybridglitches",
    "major_glitches": "hybridglitches",
    "no_logic": "nologic",
}

GOAL_MAP = {
    "ganon": "ganon",
    "fast_ganon": "crystals",
    "dungeons": "dungeons",
    "pedestal": "pedestal",
    "triforce-hunt": "triforcehunt",
    "ganonhunt": "ganonhunt",
    "completionist": "completionist",
}

SWORDS_MAP = {
    "randomized": "random",
    "assured": "assured",
    "vanilla": "vanilla",
    "swordless": "swordless",
}

ENTRANCE_MAP = {
    "none": "vanilla",
    "simple": "simple",
    "restricted": "restricted",
    "full": "full",
    "crossed": "crossed",
    "insanity": "insanity",
}

MENU_SPEED_MAP = {
    "instant": "instant",
    "fast": "double",
    "normal": "normal",
    "slow": "half",
}

SPOILER_MAP = {
    "on": "full",
    "generate": "full",
    "off": "none",
    "mystery": "none",
}


class OfflineGenerationError(RuntimeError):
    """Raised when offline generation fails."""


def build_offline_cli_args(
    opts: OnlineSeedOptions,
    clean_base_rom: Path,
    output_dir: Path,
    output_name: str,
    sprite_path: Path | None = None,
    door_shuffle: str = "vanilla",
) -> list[str]:
    """Translate OnlineSeedOptions into ALttPDoorRandomizer CLI flags."""
    args: list[str] = [
        "--rom",
        str(clean_base_rom),
        "--create_rom",
        "--outputpath",
        str(output_dir),
        "--outputname",
        output_name,
        "--logic",
        LOGIC_MAP.get(opts.glitches, "noglitches"),
        "--mode",
        opts.world_state if opts.world_state in ("open", "standard", "inverted", "retro") else "open",
        "--swords",
        SWORDS_MAP.get(opts.weapons, "random"),
        "--goal",
        GOAL_MAP.get(opts.goal, "ganon"),
        "--crystals_ganon",
        str(opts.ganon_open),
        "--crystals_gt",
        str(opts.tower_open),
        "--accessibility",
        opts.accessibility if opts.accessibility in ("items", "locations", "none") else "items",
        "--difficulty",
        opts.item_pool if opts.item_pool in ("normal", "hard", "expert") else "normal",
        "--item_functionality",
        opts.item_functionality if opts.item_functionality in ("normal", "hard", "expert") else "normal",
        "--shuffle",
        ENTRANCE_MAP.get(opts.entrance_shuffle, "vanilla"),
        "--door_shuffle",
        door_shuffle if door_shuffle in ("vanilla", "basic", "partitioned", "crossed") else "vanilla",
        "--shufflebosses",
        opts.boss_shuffle if opts.boss_shuffle in ("none", "simple", "full", "random") else "none",
        "--shuffleenemies",
        "shuffled" if opts.enemy_shuffle in ("shuffled", "random") else "none",
        "--enemy_damage",
        opts.enemy_damage if opts.enemy_damage in ("default", "shuffled", "random") else "default",
        "--enemy_health",
        opts.enemy_health if opts.enemy_health in ("default", "easy", "hard", "expert") else "default",
        "--spoiler",
        "none" if opts.tournament else SPOILER_MAP.get(opts.spoilers, "full"),
        "--heartbeep",
        opts.cosmetics.heart_speed,
        "--heartcolor",
        opts.cosmetics.heart_color,
        "--fastmenu",
        MENU_SPEED_MAP.get(opts.cosmetics.menu_speed, "normal"),
    ]

    if opts.world_state == "retro":
        args.append("--retro")

    if opts.dungeon_items in ("mc", "mcs", "full"):
        args.extend(["--mapshuffle", "--compassshuffle"])
    if opts.dungeon_items in ("mcs", "full"):
        args.extend(["--keyshuffle", "wild"])
    if opts.dungeon_items == "full":
        args.append("--bigkeyshuffle")

    if opts.pot_shuffle == "on":
        args.append("--shufflepots")
    if opts.hints == "on":
        args.append("--hints")
    if opts.tournament:
        args.append("--race")
    if opts.pseudoboots:
        args.append("--pseudoboots")

    if opts.cosmetics.quickswap or opts.allow_quickswap:
        args.append("--quickswap")
    if not opts.cosmetics.music:
        args.append("--disablemusic")
    if opts.cosmetics.msu1_resume:
        args.append("--msu_resume")
    if opts.cosmetics.reduce_flashing:
        args.append("--reduce_flashing")
    if opts.cosmetics.shuffle_sfx:
        args.append("--shuffle_sfx")

    if sprite_path and sprite_path.exists():
        args.extend(["--sprite", str(sprite_path)])

    # Forward Customizer starting equipment to offline generator when enabled
    if opts.customizer and opts.customizer.enabled:
        offline_eq_map = {
            "PegasusBoots": "Pegasus Boots",
            "MoonPearl": "Moon Pearl",
            "Flippers": "Flippers",
            "MagicMirror": "Magic Mirror",
            "Lamp": "Lamp",
            "Hookshot": "Hookshot",
            "Hammer": "Hammer",
            "FireRod": "Fire Rod",
            "IceRod": "Ice Rod",
            "CaneOfSomaria": "Cane of Somaria",
            "CaneOfByrna": "Cane of Byrna",
            "Cape": "Cape",
            "BookOfMudora": "Book of Mudora",
            "BugCatchingNet": "Bug Catching Net",
            "Shovel": "Shovel",
            "Powder": "Magic Powder",
            "Mushroom": "Mushroom",
            "Bombos": "Bombos",
            "Ether": "Ether",
            "Quake": "Quake",
            "HalfMagic": "Magic Upgrade (1/2)",
        }
        start_items: list[str] = []
        for k, v in (opts.customizer.starting_equipment or {}).items():
            if not v:
                continue
            if k in offline_eq_map:
                start_items.append(offline_eq_map[k])
            elif k == "ProgressiveGlove":
                start_items.extend(["Progressive Glove"] * int(v))
            elif k == "ProgressiveSword":
                start_items.extend(["Progressive Sword"] * int(v))
            elif k == "ProgressiveArmor":
                start_items.extend(["Progressive Armor"] * int(v))
            elif k == "ProgressiveShield":
                start_items.extend(["Progressive Shield"] * int(v))
        if start_items:
            args.extend(["--usestartinventory", "true", "--startinventory", ",".join(start_items)])

    return args


class AlttprOfflineGenerator:
    """Wrapper around ALttPDoorRandomizer for 100% offline seed generation."""

    def __init__(self, paths: AppPaths) -> None:
        self.paths = paths

    def is_available(self) -> bool:
        return (self.paths.offline_dir / "DungeonRandomizer.py").exists()

    async def generate(
        self,
        opts: OnlineSeedOptions,
        base_rom_path: Path,
        output_dir: Path,
        door_shuffle: str = "vanilla",
        lang: str = "en",
    ) -> dict[str, Any]:
        if not self.is_available():
            raise OfflineGenerationError(
                tr(lang, "offline_not_installed", path=self.paths.offline_dir)
            )

        clean_base = ensure_clean_unheadered_rom(base_rom_path, self.paths.base_rom_dir)
        output_dir.mkdir(parents=True, exist_ok=True)

        ts = int(time.time())
        safe_preset = re.sub(r"[^A-Za-z0-9_-]+", "_", opts.preset_name or "offline")
        output_name = f"ALTTPR_offline_{safe_preset}_{ts}"

        sprite_path: Path | None = None
        if opts.cosmetics.sprite and opts.cosmetics.sprite != "Link":
            safe_sprite = re.sub(r"[^A-Za-z0-9._-]+", "_", opts.cosmetics.sprite)
            candidate = self.paths.sprites_cache_dir / f"{safe_sprite}.zspr"
            if candidate.exists():
                sprite_path = candidate

        cli_args = build_offline_cli_args(
            opts=opts,
            clean_base_rom=clean_base,
            output_dir=output_dir,
            output_name=output_name,
            sprite_path=sprite_path,
            door_shuffle=door_shuffle,
        )

        cmd = [sys.executable, str(self.paths.offline_dir / "DungeonRandomizer.py"), *cli_args]
        proc = await asyncio.create_subprocess_exec(
            *cmd,
            cwd=str(self.paths.offline_dir),
            stdout=asyncio.subprocess.PIPE,
            stderr=asyncio.subprocess.PIPE,
        )
        stdout_b, stderr_b = await asyncio.wait_for(proc.communicate(), timeout=120)
        stdout = stdout_b.decode("utf-8", errors="replace")
        stderr = stderr_b.decode("utf-8", errors="replace")

        if proc.returncode != 0:
            raise OfflineGenerationError(
                tr(lang, "offline_gen_failed", code=proc.returncode, detail=(stderr or stdout))
            )

        rom_files = sorted(output_dir.glob(f"*{output_name}*.sfc"))
        if not rom_files:
            # Fallback: find newest .sfc created in output_dir during this run
            rom_files = sorted(
                (p for p in output_dir.glob("*.sfc") if p.stat().st_mtime >= ts - 2),
                key=lambda p: p.stat().st_mtime,
                reverse=True,
            )
        if not rom_files:
            raise OfflineGenerationError(
                tr(lang, "offline_no_sfc", stdout=stdout, stderr=stderr)
            )

        output_rom = rom_files[0]
        spoiler_files = sorted(output_dir.glob(f"*{output_name}*Spoiler*.txt"))
        spoiler_path = str(spoiler_files[0]) if spoiler_files else ""

        seed_match = re.search(r"Seed:\s*(\d+)", stdout)
        seed_num = seed_match.group(1) if seed_match else str(ts)

        opts_dict = opts.model_dump(exclude={"cosmetics", "customizer_json"})
        opts_dict["door_shuffle"] = door_shuffle

        return {
            "id": f"offline_{seed_num}_{ts}",
            "name": f"ALTTPR Offline {opts.preset_name} ({seed_num})",
            "source": "offline",
            "hash_id": seed_num,
            "permalink": "",
            "file_select_code": [],
            "rom_path": str(output_rom),
            "spoiler_path": spoiler_path,
            "preset": opts.preset_name,
            "settings": opts_dict,
            "cosmetics": opts.cosmetics.model_dump(),
            "tracker_params": derive_tracker_params(opts_dict),
        }
