"""Online ALTTPR (alttpr.com) API client, schema cache, sprites cache, and seed builder."""

from __future__ import annotations

import json
import re
import time
from pathlib import Path
from typing import Any

import httpx
from pydantic import BaseModel, Field
from pyz3r.alttpr import ALTTPR
from pyz3r.customizer import (
    BASE_CUSTOMIZER_PAYLOAD,
    convert2settings as convert_customizer_to_settings,
    get_starting_equipment,
)

from .config import AppPaths, CosmeticsConfig
from .i18n import normalize_lang
from .rom_manager import apply_online_seed_patch

ALTTPR_BASE_URL = "https://alttpr.com"
FALLBACK_SCHEMA_PATH = Path(__file__).resolve().parent / "alttpr_schema_fallback.json"
FALLBACK_CUSTOMIZER_PATH = Path(__file__).resolve().parent / "alttpr_customizer_fallback.json"


class CustomizerConfig(BaseModel):
    """Native ALTTPR Customizer configuration (mirrors https://alttpr.com/en/customizer)."""

    enabled: bool = False
    custom_settings: dict[str, Any] = Field(default_factory=dict)
    custom_glitches: dict[str, bool] = Field(default_factory=dict)
    starting_equipment: dict[str, int] = Field(default_factory=lambda: {"BossHeartContainer": 3})
    item_pool_overrides: dict[str, int] = Field(default_factory=dict)
    locations: dict[str, str] = Field(default_factory=dict)


class OnlineSeedOptions(BaseModel):
    """Full ALTTPR v31+ option set matching alttpr.com/randomizer/settings + customizer."""

    glitches: str = "none"
    item_placement: str = "advanced"
    dungeon_items: str = "standard"
    accessibility: str = "items"
    goal: str = "ganon"
    tower_open: str = "7"
    ganon_open: str = "7"
    world_state: str = "open"
    entrance_shuffle: str = "none"
    boss_shuffle: str = "none"
    enemy_shuffle: str = "none"
    enemy_damage: str = "default"
    enemy_health: str = "default"
    pot_shuffle: str = "off"
    hints: str = "on"
    weapons: str = "randomized"
    item_pool: str = "normal"
    item_functionality: str = "normal"
    spoilers: str = "on"
    tournament: bool = False
    allow_quickswap: bool = True
    pseudoboots: bool = False
    lang: str = "en"
    customizer: CustomizerConfig = Field(default_factory=CustomizerConfig)
    customizer_json: dict[str, Any] | None = None
    preset_name: str = "default"
    name: str = ""
    notes: str = ""
    cosmetics: CosmeticsConfig = Field(default_factory=CosmeticsConfig)


# Extra popular community presets beyond alttpr.com defaults (English default)
COMMUNITY_PRESETS: dict[str, dict[str, Any]] = {
    "open_standard": {
        "label": "Open (Classic)",
        "description": "Open world, 7 crystals, randomized swords, tournament standard.",
        "options": {
            "glitches": "none",
            "item_placement": "advanced",
            "dungeon_items": "standard",
            "accessibility": "items",
            "goal": "ganon",
            "tower_open": "7",
            "ganon_open": "7",
            "world_state": "open",
            "entrance_shuffle": "none",
            "boss_shuffle": "none",
            "enemy_shuffle": "none",
            "pot_shuffle": "off",
            "hints": "on",
            "weapons": "randomized",
            "item_pool": "normal",
            "item_functionality": "normal",
            "enemy_damage": "default",
            "enemy_health": "default",
        },
    },
    "beginner": {
        "label": "Beginner",
        "description": "Standard mode, assured sword, 100% locations accessible.",
        "options": {
            "glitches": "none",
            "item_placement": "basic",
            "dungeon_items": "standard",
            "accessibility": "locations",
            "goal": "ganon",
            "tower_open": "7",
            "ganon_open": "7",
            "world_state": "standard",
            "entrance_shuffle": "none",
            "boss_shuffle": "none",
            "enemy_shuffle": "none",
            "pot_shuffle": "off",
            "hints": "off",
            "weapons": "assured",
            "item_pool": "normal",
            "item_functionality": "normal",
            "enemy_damage": "default",
            "enemy_health": "default",
        },
    },
    "keysanity": {
        "label": "Keysanity",
        "description": "Keys, maps, and compasses shuffled across all of Hyrule.",
        "options": {
            "glitches": "none",
            "item_placement": "advanced",
            "dungeon_items": "full",
            "accessibility": "items",
            "goal": "ganon",
            "tower_open": "7",
            "ganon_open": "7",
            "world_state": "open",
            "entrance_shuffle": "none",
            "boss_shuffle": "none",
            "enemy_shuffle": "none",
            "pot_shuffle": "off",
            "hints": "on",
            "weapons": "randomized",
            "item_pool": "normal",
            "item_functionality": "normal",
            "enemy_damage": "default",
            "enemy_health": "default",
        },
    },
    "fast_ganon_5": {
        "label": "Fast Ganon (5 Crystals)",
        "description": "Brisk run: Ganon vulnerable after 5 crystals with no GT required.",
        "options": {
            "glitches": "none",
            "item_placement": "advanced",
            "dungeon_items": "standard",
            "accessibility": "items",
            "goal": "fast_ganon",
            "tower_open": "5",
            "ganon_open": "5",
            "world_state": "open",
            "entrance_shuffle": "none",
            "boss_shuffle": "none",
            "enemy_shuffle": "none",
            "pot_shuffle": "off",
            "hints": "on",
            "weapons": "randomized",
            "item_pool": "normal",
            "item_functionality": "normal",
            "enemy_damage": "default",
            "enemy_health": "default",
        },
    },
    "inverted": {
        "label": "Inverted",
        "description": "Start in the Dark World with inverted portals and mirror.",
        "options": {
            "glitches": "none",
            "item_placement": "advanced",
            "dungeon_items": "standard",
            "accessibility": "items",
            "goal": "ganon",
            "tower_open": "7",
            "ganon_open": "7",
            "world_state": "inverted",
            "entrance_shuffle": "none",
            "boss_shuffle": "none",
            "enemy_shuffle": "none",
            "pot_shuffle": "off",
            "hints": "on",
            "weapons": "randomized",
            "item_pool": "normal",
            "item_functionality": "normal",
            "enemy_damage": "default",
            "enemy_health": "default",
        },
    },
    "crosskeys": {
        "label": "Crosskeys",
        "description": "Crossed Entrance Shuffle + full Keysanity + Fast Ganon.",
        "options": {
            "glitches": "none",
            "item_placement": "advanced",
            "dungeon_items": "full",
            "accessibility": "items",
            "goal": "fast_ganon",
            "tower_open": "7",
            "ganon_open": "7",
            "world_state": "open",
            "entrance_shuffle": "crossed",
            "boss_shuffle": "none",
            "enemy_shuffle": "none",
            "pot_shuffle": "off",
            "hints": "on",
            "weapons": "randomized",
            "item_pool": "normal",
            "item_functionality": "normal",
            "enemy_damage": "default",
            "enemy_health": "default",
        },
    },
    "enemizer": {
        "label": "Enemizer",
        "description": "Randomized bosses and enemies with standard damage and health.",
        "options": {
            "glitches": "none",
            "item_placement": "advanced",
            "dungeon_items": "standard",
            "accessibility": "items",
            "goal": "ganon",
            "tower_open": "7",
            "ganon_open": "7",
            "world_state": "open",
            "entrance_shuffle": "none",
            "boss_shuffle": "random",
            "enemy_shuffle": "shuffled",
            "pot_shuffle": "off",
            "hints": "on",
            "weapons": "randomized",
            "item_pool": "normal",
            "item_functionality": "normal",
            "enemy_damage": "default",
            "enemy_health": "default",
        },
    },
    "triforce_hunt": {
        "label": "Triforce Hunt",
        "description": "Find 20 Triforce pieces scattered across Hyrule.",
        "options": {
            "glitches": "none",
            "item_placement": "advanced",
            "dungeon_items": "standard",
            "accessibility": "items",
            "goal": "triforce-hunt",
            "tower_open": "7",
            "ganon_open": "7",
            "world_state": "open",
            "entrance_shuffle": "none",
            "boss_shuffle": "none",
            "enemy_shuffle": "none",
            "pot_shuffle": "off",
            "hints": "on",
            "weapons": "randomized",
            "item_pool": "normal",
            "item_functionality": "normal",
            "enemy_damage": "default",
            "enemy_health": "default",
        },
    },
    "retro": {
        "label": "Retro",
        "description": "Universal keys, rupee arrows, and Zelda 1 style take-any caves.",
        "options": {
            "glitches": "none",
            "item_placement": "advanced",
            "dungeon_items": "standard",
            "accessibility": "items",
            "goal": "ganon",
            "tower_open": "7",
            "ganon_open": "7",
            "world_state": "retro",
            "entrance_shuffle": "none",
            "boss_shuffle": "none",
            "enemy_shuffle": "none",
            "pot_shuffle": "off",
            "hints": "on",
            "weapons": "randomized",
            "item_pool": "normal",
            "item_functionality": "normal",
            "enemy_damage": "default",
            "enemy_health": "default",
        },
    },
    "quick": {
        "label": "Quick (0 Crystals)",
        "description": "Fast Ganon open from minute one for very short runs.",
        "options": {
            "glitches": "none",
            "item_placement": "basic",
            "dungeon_items": "standard",
            "accessibility": "none",
            "goal": "fast_ganon",
            "tower_open": "0",
            "ganon_open": "0",
            "world_state": "open",
            "entrance_shuffle": "none",
            "boss_shuffle": "none",
            "enemy_shuffle": "none",
            "pot_shuffle": "off",
            "hints": "off",
            "weapons": "assured",
            "item_pool": "normal",
            "item_functionality": "normal",
            "enemy_damage": "default",
            "enemy_health": "default",
        },
    },
    "nightmare": {
        "label": "Nightmare",
        "description": "Inverted + Insanity Entrance + Keysanity + Swordless + Expert Enemizer.",
        "options": {
            "glitches": "none",
            "item_placement": "advanced",
            "dungeon_items": "full",
            "accessibility": "none",
            "goal": "ganon",
            "tower_open": "7",
            "ganon_open": "7",
            "world_state": "inverted",
            "entrance_shuffle": "insanity",
            "boss_shuffle": "random",
            "enemy_shuffle": "random",
            "pot_shuffle": "off",
            "hints": "off",
            "weapons": "swordless",
            "item_pool": "expert",
            "item_functionality": "expert",
            "enemy_damage": "random",
            "enemy_health": "expert",
        },
    },
}

COMMUNITY_PRESETS_ES: dict[str, dict[str, str]] = {
    "open_standard": {
        "label": "Open (Clásico)",
        "description": "Mundo abierto, 7 cristales, espadas aleatorias, estándar de torneos.",
    },
    "beginner": {
        "label": "Principiante",
        "description": "Modo Standard, espada asegurada con el tío, 100% localizaciones.",
    },
    "keysanity": {
        "label": "Keysanity",
        "description": "Llaves, mapas y brújulas mezclados por todo Hyrule.",
    },
    "fast_ganon_5": {
        "label": "Fast Ganon (5 Cristales)",
        "description": "Partida ágil: Ganon vulnerable tras 5 cristales sin necesidad de torre.",
    },
    "inverted": {
        "label": "Inverted",
        "description": "Empiezas en el Mundo Oscuro con portales invertidos.",
    },
    "crosskeys": {
        "label": "Crosskeys",
        "description": "Entrance Shuffle Crossed + Keysanity completo + Fast Ganon.",
    },
    "enemizer": {
        "label": "Enemizer",
        "description": "Jefes y enemigos aleatorios con daño y vida estándar.",
    },
    "triforce_hunt": {
        "label": "Triforce Hunt",
        "description": "Encuentra 20 piezas de la Trifuerza repartidas por todo el mapa.",
    },
    "retro": {
        "label": "Retro",
        "description": "Llaves universales, flechas con rupias y tiendas aleatorias estilo Zelda 1.",
    },
    "quick": {
        "label": "Quick (0 Cristales)",
        "description": "Fast Ganon abierto desde el minuto 1 para partidas muy cortas.",
    },
    "nightmare": {
        "label": "Nightmare",
        "description": "Inverted + Insanity Entrance + Keysanity + Swordless + Enemizer Expert.",
    },
}


def get_community_presets(lang: str = "en") -> dict[str, dict[str, Any]]:
    """Return community presets with localized labels and descriptions."""
    code = normalize_lang(lang)
    if code == "es":
        localized: dict[str, dict[str, Any]] = {}
        for key, preset in COMMUNITY_PRESETS.items():
            ov = COMMUNITY_PRESETS_ES.get(key, {})
            localized[key] = {
                **preset,
                "label": ov.get("label", preset["label"]),
                "description": ov.get("description", preset["description"]),
            }
        return localized
    return COMMUNITY_PRESETS


def build_alttpr_api_payload(opts: OnlineSeedOptions) -> tuple[dict[str, Any], str]:
    """Build exact POST JSON payload and endpoint for alttpr.com (standard or customizer)."""
    import copy

    if opts.customizer_json:
        payload = convert_customizer_to_settings(
            customizer_save=opts.customizer_json,
            tournament=opts.tournament,
            spoilers=opts.spoilers,
        )
        payload["allow_quickswap"] = opts.allow_quickswap
        payload["lang"] = opts.lang
        if opts.name:
            payload["name"] = opts.name
        if opts.notes:
            payload["notes"] = opts.notes
        return payload, "/api/customizer"

    if opts.customizer and opts.customizer.enabled:
        payload = copy.deepcopy(BASE_CUSTOMIZER_PAYLOAD)
        payload["glitches"] = opts.glitches
        payload["item_placement"] = opts.item_placement
        payload["dungeon_items"] = opts.dungeon_items
        payload["accessibility"] = opts.accessibility
        payload["goal"] = opts.goal
        payload["crystals"] = {
            "ganon": str(opts.ganon_open),
            "tower": str(opts.tower_open),
        }
        payload["mode"] = opts.world_state
        payload["weapons"] = opts.weapons
        payload["hints"] = opts.hints
        payload["item"] = {
            "pool": opts.item_pool,
            "functionality": opts.item_functionality,
        }
        payload["tournament"] = bool(opts.tournament)
        payload["spoilers"] = "off" if opts.tournament and opts.spoilers == "on" else opts.spoilers
        payload["lang"] = opts.lang
        payload["allow_quickswap"] = bool(opts.allow_quickswap)
        payload["pseudoboots"] = bool(opts.pseudoboots)
        payload["enemizer"] = {
            "boss_shuffle": opts.boss_shuffle,
            "enemy_shuffle": opts.enemy_shuffle,
            "enemy_damage": opts.enemy_damage,
            "enemy_health": opts.enemy_health,
            "pot_shuffle": opts.pot_shuffle,
        }
        payload["name"] = opts.name or ""
        payload["notes"] = opts.notes or ""

        # Apply custom.* rules & ROM settings
        for k, v in (opts.customizer.custom_settings or {}).items():
            payload["custom"][k] = v
        for k, v in (opts.customizer.custom_glitches or {}).items():
            payload["custom"][k] = bool(v)

        # Apply starting equipment (eq)
        eq_list: list[str] = []
        eq_map = opts.customizer.starting_equipment or {"BossHeartContainer": 3}
        for eq_key, eq_val in eq_map.items():
            if eq_val:
                eq_list.extend(get_starting_equipment(eq_key, int(eq_val)))
        payload["eq"] = eq_list or ["BossHeartContainer", "BossHeartContainer", "BossHeartContainer"]

        # Apply custom item pool counts
        for item_key, item_cnt in (opts.customizer.item_pool_overrides or {}).items():
            if item_key in payload["custom"]["item"]["count"]:
                payload["custom"]["item"]["count"][item_key] = max(0, int(item_cnt))

        # Apply plandomizer fixed locations if provided
        if opts.customizer.locations:
            payload["l"] = dict(opts.customizer.locations)

        return payload, "/api/customizer"

    payload: dict[str, Any] = {
        "glitches": opts.glitches,
        "item_placement": opts.item_placement,
        "dungeon_items": opts.dungeon_items,
        "accessibility": opts.accessibility,
        "goal": opts.goal,
        "crystals": {
            "ganon": str(opts.ganon_open),
            "tower": str(opts.tower_open),
        },
        "mode": opts.world_state,
        "entrances": opts.entrance_shuffle,
        "hints": opts.hints,
        "weapons": opts.weapons,
        "item": {
            "pool": opts.item_pool,
            "functionality": opts.item_functionality,
        },
        "tournament": bool(opts.tournament),
        "spoilers": "off" if opts.tournament and opts.spoilers == "on" else opts.spoilers,
        "lang": opts.lang,
        "allow_quickswap": bool(opts.allow_quickswap),
        "pseudoboots": bool(opts.pseudoboots),
        "enemizer": {
            "boss_shuffle": opts.boss_shuffle,
            "enemy_shuffle": opts.enemy_shuffle,
            "enemy_damage": opts.enemy_damage,
            "enemy_health": opts.enemy_health,
            "pot_shuffle": opts.pot_shuffle,
        },
    }
    if opts.name:
        payload["name"] = opts.name
    if opts.notes:
        payload["notes"] = opts.notes
    return payload, "/api/randomizer"


def derive_tracker_params(opts: dict[str, Any]) -> dict[str, Any]:
    """Map ALTTPR seed options to ALTTPR Community Tracker (Dunka) launcher parameters."""
    world_state = opts.get("world_state") or opts.get("mode") or "open"
    dungeon_items = opts.get("dungeon_items", "standard")
    entrance = opts.get("entrance_shuffle") or opts.get("entrances") or "none"
    goal = opts.get("goal", "ganon")
    weapons = opts.get("weapons", "randomized")
    enemy_shuffle = opts.get("enemy_shuffle") or opts.get("enemizer", {}).get("enemy_shuffle", "none")
    boss_shuffle = opts.get("boss_shuffle") or opts.get("enemizer", {}).get("boss_shuffle", "none")

    if world_state == "inverted":
        world_flag = "I"
    elif world_state == "retro":
        world_flag = "R"
    elif world_state == "standard":
        world_flag = "S"
    else:
        world_flag = "O"

    if dungeon_items == "full":
        key_flag = "K"
    elif dungeon_items in ("mc", "mcs"):
        key_flag = "M"
    else:
        key_flag = "N"

    entrance_flag = "E" if entrance != "none" else "N"
    sword_flag = "S" if weapons == "swordless" else "N"

    return {
        "world_state": world_state,
        "dungeon_items": dungeon_items,
        "entrance_shuffle": entrance,
        "goal": goal,
        "weapons": weapons,
        "enemizer": enemy_shuffle != "none" or boss_shuffle != "none",
        "crystals_ganon": str(opts.get("ganon_open", opts.get("crystals", {}).get("ganon", "7"))),
        "crystals_tower": str(opts.get("tower_open", opts.get("crystals", {}).get("tower", "7"))),
        "dunka_mode": f"{world_flag}{key_flag}{entrance_flag}{sword_flag}",
    }


def extract_hash_from_input(raw: str) -> str:
    """Accept either a bare hash (e.g. 'abc123XYZ') or a full alttpr.com/h/... URL."""
    text = raw.strip()
    m = re.search(r"/h/([A-Za-z0-9]+)", text)
    if m:
        return m.group(1)
    return text


class AlttprOnlineClient:
    """Async client for alttpr.com with local caching for schema, sprites, and BPS."""

    def __init__(self, paths: AppPaths, base_url: str = ALTTPR_BASE_URL) -> None:
        self.paths = paths
        self.base_url = base_url.rstrip("/")
        self._schema_cache: dict[str, Any] | None = None
        self._schema_ts: float = 0.0
        self._sprites_cache: list[dict[str, Any]] | None = None
        self._sprites_ts: float = 0.0

    async def check_connectivity(self) -> bool:
        try:
            async with httpx.AsyncClient(timeout=4.0) as client:
                r = await client.get(f"{self.base_url}/randomizer/settings")
                return r.status_code == 200
        except Exception:
            return False

    async def get_schema(self, force_refresh: bool = False) -> dict[str, Any]:
        """Return live alttpr.com/randomizer/settings or local cached/fallback schema."""
        cache_file = self.paths.data_dir / "alttpr_schema_cache.json"
        now = time.time()
        if not force_refresh and self._schema_cache and (now - self._schema_ts < 3600):
            return self._schema_cache

        try:
            async with httpx.AsyncClient(timeout=8.0) as client:
                r = await client.get(f"{self.base_url}/randomizer/settings")
                r.raise_for_status()
                data = r.json()
                self._schema_cache = data
                self._schema_ts = now
                self.paths.ensure_dirs()
                cache_file.write_text(json.dumps(data, indent=2), encoding="utf-8")
                return data
        except Exception:
            if cache_file.exists():
                self._schema_cache = json.loads(cache_file.read_text(encoding="utf-8"))
                return self._schema_cache
            if FALLBACK_SCHEMA_PATH.exists():
                self._schema_cache = json.loads(FALLBACK_SCHEMA_PATH.read_text(encoding="utf-8"))
                return self._schema_cache
            raise

    async def get_sprites(self, force_refresh: bool = False) -> list[dict[str, Any]]:
        """Return sprite catalog from alttpr.com/sprites (cached locally)."""
        cache_file = self.paths.sprites_cache_dir / "catalog.json"
        now = time.time()
        if not force_refresh and self._sprites_cache and (now - self._sprites_ts < 3600):
            return self._sprites_cache

        try:
            async with httpx.AsyncClient(timeout=10.0) as client:
                r = await client.get(f"{self.base_url}/sprites")
                r.raise_for_status()
                sprites = r.json()
                self._sprites_cache = sprites
                self._sprites_ts = now
                self.paths.ensure_dirs()
                cache_file.write_text(json.dumps(sprites, indent=2), encoding="utf-8")
                return sprites
        except Exception:
            if cache_file.exists():
                self._sprites_cache = json.loads(cache_file.read_text(encoding="utf-8"))
                return self._sprites_cache
            return [{"name": "Link", "author": "Nintendo", "file": "", "preview": "", "tags": ["Link"]}]

    async def get_sprite_bytes(self, sprite_name: str) -> bytes | None:
        """Return cached or freshly downloaded .zspr bytes for the named sprite."""
        if not sprite_name or sprite_name == "Link":
            return None

        safe_name = re.sub(r"[^A-Za-z0-9._-]+", "_", sprite_name)
        local_zspr = self.paths.sprites_cache_dir / f"{safe_name}.zspr"
        if local_zspr.exists():
            return local_zspr.read_bytes()

        sprites = await self.get_sprites()
        match = next((s for s in sprites if s.get("name", "").lower() == sprite_name.lower()), None)
        if not match or not match.get("file"):
            return None

        async with httpx.AsyncClient(timeout=15.0) as client:
            r = await client.get(match["file"])
            r.raise_for_status()
            data = r.content
            self.paths.ensure_dirs()
            local_zspr.write_bytes(data)
            return data

    async def generate_and_patch(
        self,
        opts: OnlineSeedOptions,
        base_rom_path: Path,
        output_dir: Path,
    ) -> dict[str, Any]:
        """Generate a new seed on alttpr.com and patch it onto the base ROM."""
        payload, endpoint = build_alttpr_api_payload(opts)
        seed = await ALTTPR.generate(settings=payload, endpoint=endpoint, baseurl=self.base_url)
        return await self._patch_retrieved_seed(
            seed=seed,
            base_rom_path=base_rom_path,
            output_dir=output_dir,
            cosmetics=opts.cosmetics,
            preset_name=opts.preset_name,
            source="online",
            opts_dict=opts.model_dump(exclude={"cosmetics", "customizer_json"}),
        )

    async def retrieve_and_patch(
        self,
        hash_or_url: str,
        base_rom_path: Path,
        output_dir: Path,
        cosmetics: CosmeticsConfig,
        source: str = "hash",
    ) -> dict[str, Any]:
        """Retrieve an existing seed by hash/URL (or daily) and patch it locally."""
        hash_id = extract_hash_from_input(hash_or_url)
        seed = await ALTTPR.retrieve(hash_id=hash_id, baseurl=self.base_url)
        meta = seed.data.get("spoiler", {}).get("meta", {}) if isinstance(seed.data, dict) else {}
        return await self._patch_retrieved_seed(
            seed=seed,
            base_rom_path=base_rom_path,
            output_dir=output_dir,
            cosmetics=cosmetics,
            preset_name=source,
            source=source,
            opts_dict=meta,
        )

    async def daily_and_patch(
        self,
        base_rom_path: Path,
        output_dir: Path,
        cosmetics: CosmeticsConfig,
    ) -> dict[str, Any]:
        """Fetch today's ALTTPR Daily Challenge and patch it locally."""
        helper = ALTTPR(baseurl=self.base_url)
        daily_hash = await helper.find_daily_hash()
        return await self.retrieve_and_patch(
            hash_or_url=daily_hash,
            base_rom_path=base_rom_path,
            output_dir=output_dir,
            cosmetics=cosmetics,
            source="daily",
        )

    async def _patch_retrieved_seed(
        self,
        seed: ALTTPR,
        base_rom_path: Path,
        output_dir: Path,
        cosmetics: CosmeticsConfig,
        preset_name: str,
        source: str,
        opts_dict: dict[str, Any],
    ) -> dict[str, Any]:
        bps_patch = await seed.get_patch_base()
        sprite_bytes = await self.get_sprite_bytes(cosmetics.sprite)

        safe_preset = re.sub(r"[^A-Za-z0-9_-]+", "_", preset_name or "seed")
        rom_filename = f"ALTTPR_{safe_preset}_{seed.hash}.sfc"
        output_rom = output_dir / rom_filename

        apply_online_seed_patch(
            base_rom_path=base_rom_path,
            bps_patch=bps_patch,
            seed_data=seed.data,
            output_path=output_rom,
            cosmetics=cosmetics,
            sprite_bytes=sprite_bytes,
            dest_clean_dir=self.paths.base_rom_dir,
        )

        spoiler_path = ""
        spoiler_data = seed.data.get("spoiler") if isinstance(seed.data, dict) else None
        if spoiler_data and len(spoiler_data) > 1:
            spoiler_file = output_dir / f"ALTTPR_{safe_preset}_{seed.hash}_spoiler.json"
            spoiler_file.write_text(json.dumps(spoiler_data, indent=2), encoding="utf-8")
            spoiler_path = str(spoiler_file)

        try:
            file_code = list(seed.code)
        except Exception:
            file_code = []

        return {
            "id": f"alttpr_{seed.hash}_{int(time.time())}",
            "name": f"ALTTPR {preset_name} ({seed.hash})",
            "source": source,
            "hash_id": seed.hash,
            "permalink": seed.url,
            "file_select_code": file_code,
            "rom_path": str(output_rom),
            "spoiler_path": spoiler_path,
            "preset": preset_name,
            "settings": opts_dict,
            "cosmetics": cosmetics.model_dump(),
            "tracker_params": derive_tracker_params(opts_dict),
        }
