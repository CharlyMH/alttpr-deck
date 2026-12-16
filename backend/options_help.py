"""Official ALTTPR option explanations in English and Spanish (based on https://alttpr.com/en/options)."""

from __future__ import annotations

from typing import Any

from .i18n import normalize_lang

OPTIONS_HELP_EN: dict[str, dict[str, Any]] = {
    "world_state": {
        "title": "World State",
        "summary": "Defines the starting rules of Hyrule, the opening sequence, and how Light World and Dark World connect.",
        "values": {
            "standard": "Standard: Keeps the original opening where you rescue Zelda from Hyrule Castle and escort her to Sanctuary. Uncle always gives a weapon or useful item to clear the prologue, and you get a light cone in the sewers without needing the Lamp.",
            "open": "Open: Starts as if the prologue is already completed (Zelda rescued). You can spawn at Link's House or Sanctuary and explore Hyrule freely; castle chests remain closed.",
            "inverted": "Inverted: Start in the Dark World and work your way into the Light World to defeat Ganon. Portals go from Dark to Light, the Magic Mirror goes from Light to Dark, Ganon's Tower and Agahnim's Tower swap places, and without the Moon Pearl you become a bunny in the Light World. Recommended for experienced players.",
            "retro": "Retro: Tribute to the original NES Legend of Zelda. Bows fire rupees (after buying the 80-rupee quiver at a shop), small keys are universal (and purchasable in shops), and 5 random caves become 'Take-Any' caves (Heart Container / Potion or Sword upgrade).",
        },
    },
    "glitches": {
        "title": "Glitches Required",
        "summary": "Specifies what level of glitches the randomizer logic may require to complete the seed.",
        "values": {
            "none": "None: Requires zero glitch knowledge. The entire seed is completable with standard gameplay.",
            "overworld_glitches": "Overworld Glitches (OWG): May require overworld glitches (Boots clips, Mirror clips, Dungeon Bunny Revival, Super Bunny, Surfing Bunny, Water Walk) and minor glitches.",
            "hybrid_major_glitches": "Hybrid Major Glitches (HMG): Everything in OWG plus bootless underworld clips (including 1-frame clips) and fake-world rules.",
            "major_glitches": "Major Glitches: Everything above plus Fake Flutes, screenwraps, and advanced bootless clips in both overworld and underworld.",
            "no_logic": "No Logic: No placement logic at all. Items can be anywhere; usually requires advanced major glitches and in rare cases may be unbeatable.",
        },
    },
    "item_placement": {
        "title": "Item Placement",
        "summary": "Controls how obscure or demanding progression item locations are allowed to be.",
        "values": {
            "basic": "Basic: Aimed at newer players or relaxed runs. Avoids obscure or technical checks (such as Bumper Cave without Hookshot) and ensures reasonable sword/defense upgrades for late-game dungeons.",
            "advanced": "Advanced: Aimed at experienced players. Maximizes valid glitchless placements (for example, dark torch rooms may require Fire Rod instead of Lamp).",
        },
    },
    "accessibility": {
        "title": "Accessibility",
        "summary": "Guarantees how many items or locations on the map must be reachable according to logic.",
        "values": {
            "items": "100% Inventory: Guarantees all inventory items can be obtained, even if a non-essential key can be softlocked by inefficient key usage.",
            "locations": "100% Locations: Guarantees all 216 locations in the game can always be opened regardless of key spending order (for example, a Big Key will never be inside its own Big Chest).",
            "none": "Beatable Only: Only guarantees the final goal can be completed. Non-mandatory items or dungeons may be unreachable.",
        },
    },
    "hints": {
        "title": "Hints",
        "summary": "Enables or disables helpful hints on telepathic tiles across Hyrule (pointing to key item locations or barren areas).",
        "values": {
            "on": "On: Telepathic tiles display useful hints for the current seed.",
            "off": "Off: Telepathic tiles show flavor text with no seed hints.",
        },
    },
    "spoilers": {
        "title": "Spoilers (Spoiler Log)",
        "summary": "Determines whether a solution log (listing where every item is placed) is generated and saved alongside the seed.",
        "values": {
            "on": "On: Includes the full Spoiler Log (viewable from the History tab if you get stuck).",
            "off": "Off: No Spoiler Log is generated.",
            "generate": "Generate: Allows generating the spoiler after finishing or on demand.",
            "mystery": "Mystery: Hides both rules and spoiler for surprise runs.",
        },
    },
    "tournament": {
        "title": "Race / Tournament Mode",
        "summary": "Configures the ROM as a competitive Race ROM.",
        "values": {
            "false": "No: Normal seed with standard options and spoiler according to settings.",
            "true": "Yes: Hides the Spoiler Log and enforces standard competitive race rules.",
        },
    },
    "allow_quickswap": {
        "title": "Allow Quickswap (ROM)",
        "summary": "Allows cycling through equipped inventory items in-game by pressing L and R without opening the pause menu.",
        "values": {
            "true": "Yes: Allows using Quickswap (L/R) in the generated ROM.",
            "false": "No: Disables Quickswap support in the seed.",
        },
    },
    "pseudoboots": {
        "title": "Pseudo Boots",
        "summary": "Allows dashing as if you had Pegasus Boots from the start (without counting logically as owning Boots for bonking trees or bookshelves until you actually find them).",
        "values": {
            "false": "No: Classic behavior.",
            "true": "Yes: Allows dashing before acquiring the Pegasus Boots.",
        },
    },
    "goal": {
        "title": "Goal",
        "summary": "The victory condition required to finish the seed.",
        "values": {
            "ganon": "Defeat Ganon: Climb Ganon's Tower (after collecting the required crystals) and defeat Ganon.",
            "fast_ganon": "Fast Ganon: Defeat Ganon once you have the required crystals; the Pyramid hole starts open without needing to climb Ganon's Tower.",
            "dungeons": "All Dungeons: Clear every dungeon in the game (all 3 pendants, all 7 crystals, Agahnim's Tower, and Ganon's Tower).",
            "pedestal": "Master Sword Pedestal: Collect all 3 pendants and pull the Triforce from the Master Sword Pedestal in the Lost Woods.",
            "triforce-hunt": "Triforce Pieces: Collect 20 of 30 Triforce pieces scattered across Hyrule and bring them to Murahdahla near Hyrule Castle.",
            "ganonhunt": "Ganonhunt: Collect 40 of 50 Triforce pieces to make Ganon vulnerable, then defeat him (the Pyramid hole starts open).",
            "completionist": "Completionist: Collect every item and complete every single dungeon.",
        },
    },
    "tower_open": {
        "title": "Open Tower (GT Crystals)",
        "summary": "Number of crystals required to break the seal and enter Ganon's Tower.",
        "values": {
            "0": "0 (None): Ganon's Tower is open from the start.",
            "random": "Random: Picks a random number from 0 to 7, shown on a sign outside Ganon's Tower (or Hyrule Castle in Inverted).",
        },
    },
    "ganon_open": {
        "title": "Ganon Vulnerable (Crystals)",
        "summary": "Number of crystals required to damage and defeat Ganon in the Pyramid.",
        "values": {
            "0": "0 (None): Ganon is vulnerable as soon as you reach him.",
            "random": "Random: Picks a random number from 0 to 7, shown on a sign at the Pyramid (or Hyrule Castle in Inverted).",
        },
    },
    "dungeon_items": {
        "title": "Dungeon Item Shuffle",
        "summary": "Decides whether Maps, Compasses, Small Keys, and Big Keys stay inside their own dungeon or are shuffled across Hyrule.",
        "values": {
            "standard": "Standard: All dungeon items stay inside their own dungeon (shuffled among its chests).",
            "mc": "MC Shuffle: Maps and Compasses can appear anywhere in the world. Keys stay in their own dungeon.",
            "mcs": "MCS Shuffle: Maps, Compasses, and Small Keys are shuffled across Hyrule. Big Keys stay in their own dungeon.",
            "full": "Full Shuffle (Keysanity): Maps, Compasses, Small Keys, and Big Keys are all shuffled worldwide. The world map also hides dungeon prizes until you find each dungeon's Map.",
        },
    },
    "entrance_shuffle": {
        "title": "Entrance Shuffle",
        "summary": "Shuffles where doors, caves, holes, and dungeon entrances lead. Overworld screen transitions do not change.",
        "values": {
            "none": "None: All entrances lead to their original destinations.",
            "simple": "Simple: Groups entrances by type (single-entrance dungeons together, multi-entrance dungeons together, single-entrance caves together, Death Mountain kept in its area).",
            "restricted": "Restricted: Like Simple, but all non-dungeon entrances (including Death Mountain) are shuffled together.",
            "full": "Full: All dungeons and caves are shuffled together, keeping entrance/exit pairs coupled within the same world.",
            "crossed": "Crossed: Like Full, but multi-entrance caves and dungeons can connect Light World to Dark World.",
            "insanity": "Insanity: Like Crossed, but decouples exits (leaving through a door may place you somewhere else on the map) and decouples drop-down holes.",
        },
    },
    "__door_shuffle": {
        "title": "Door Shuffle (Offline Engine Only)",
        "summary": "Only applies when generating seeds with the Offline engine (ALttPDoorRandomizer). Shuffles interior doors and rooms inside dungeons.",
        "values": {
            "vanilla": "Vanilla (Normal): Original interior room layout for every dungeon.",
            "basic": "Basic: Shuffles rooms and interior doors within each individual dungeon.",
            "partitioned": "Partitioned: Shuffles doors by grouping dungeons into partitions.",
            "crossed": "Crossed: Interior doors of one dungeon can connect directly into rooms of completely different dungeons.",
        },
    },
    "weapons": {
        "title": "Swords (Weapons)",
        "summary": "Controls where the 4 progressive swords appear (or whether swords are removed entirely).",
        "values": {
            "randomized": "Randomized: All 4 swords are shuffled across Hyrule. In Standard mode, Uncle always gives a weapon or useful tool.",
            "assured": "Assured: You start the game already equipped with the Fighter's Sword.",
            "vanilla": "Vanilla: All 4 swords remain in their vanilla locations (Uncle, Pedestal, Blacksmiths, and Pyramid Fairy).",
            "swordless": "Swordless: All swords are removed and replaced with 20 rupees. Ganon and Agahnim's barrier are broken with the Hammer, curtains are pre-cut, and medallions can be activated with Hammer/Book.",
        },
    },
    "item_pool": {
        "title": "Item Pool",
        "summary": "Adjusts difficulty by reducing maximum hearts, mail upgrades, swords, shields, and capacity upgrades available in the pool.",
        "values": {
            "normal": "Normal: Up to 20 hearts, Red Mail, Golden Sword, Mirror Shield, and Silver Arrows.",
            "hard": "Hard: Max 14 hearts, Green Mail only, Tempered Sword, Fire Shield, no bomb/arrow capacity upgrades, and no Silver Arrows (except Swordless).",
            "expert": "Expert: Max 8 hearts, Green Mail only, Master Sword, and Fighter's Shield.",
            "crowd_control": "Crowd Control: Item pool tailored for interactive Crowd Control runs.",
        },
    },
    "item_functionality": {
        "title": "Item Functionality",
        "summary": "Reduces the effectiveness of potions, fairies, Cape, Magic Powder, and consumables for extra challenge.",
        "values": {
            "normal": "Normal: Potions heal 20 hearts / 100% magic, Bug Net catches fairies, Powder on Anti-Fairies spawns a fairy.",
            "hard": "Hard: Potions heal 7 hearts / 50% magic, Bug Net does NOT catch fairies, Cape drains double magic, and Shields do not block lasers.",
            "expert": "Expert: Potions heal 4 hearts / 25% magic, no bottled fairies via Bug Net, and heavier magic drain.",
        },
    },
    "boss_shuffle": {
        "title": "Boss Shuffle (Enemizer)",
        "summary": "Randomizes which boss waits at the end of each dungeon (excluding both Agahnim fights and Ganon).",
        "values": {
            "none": "None: Every boss stays in its original dungeon.",
            "simple": "Simple: Shuffles all original bosses including the 3 repeated GT bosses (Armos, Lanmolas, and Moldorm appear twice).",
            "full": "Full: Like Simple, except the 3 repeated bosses are chosen randomly.",
            "random": "Random: Every dungeon receives a completely random boss (a boss may appear multiple times or not at all).",
        },
    },
    "enemy_shuffle": {
        "title": "Enemy Shuffle (Enemizer)",
        "summary": "Shuffles regular enemies in rooms and dungeons while ensuring mandatory kill rooms remain clearable.",
        "values": {
            "none": "None: Enemies remain in their original spots.",
            "shuffled": "Shuffled: Randomized enemies in rooms. Thieves are killable; bushes and flying tiles stay vanilla.",
            "random": "Random: Like Shuffled, plus randomizes bush enemies, tile patterns, and 50% of Thieves may be unkillable.",
        },
    },
    "enemy_damage": {
        "title": "Enemy Damage",
        "summary": "Modifies how much damage enemy attacks deal.",
        "values": {
            "default": "Default: Vanilla enemy damage.",
            "shuffled": "Shuffled: Swaps damage tables between enemies.",
            "random": "Random: Assigns random damage values (including potential lethal hits from unexpected enemies).",
        },
    },
    "enemy_health": {
        "title": "Enemy Health",
        "summary": "Modifies hit points of regular enemies.",
        "values": {
            "default": "Default: Vanilla enemy health.",
            "easy": "Easy: Weaker enemies (1–4 HP).",
            "hard": "Hard: Tougher enemies (2–15 HP).",
            "expert": "Expert: Very tough enemies (2–30 HP).",
        },
    },
    "pot_shuffle": {
        "title": "Pot Shuffle",
        "summary": "Shuffles items hidden underneath pots within each room (switches, keys, fairies, hearts, etc.).",
        "values": {
            "off": "Off: Pots keep their original contents.",
            "on": "On: Pot contents are shuffled within the same room.",
        },
    },
    # Cosmetics help entries
    "cosmetic_heart_color": {
        "title": "Heart Color",
        "summary": "Changes the color of HUD hearts (Red, Blue, Green, or Yellow). You can also randomize among your starred favorites for every seed.",
        "values": {},
    },
    "cosmetic_heart_speed": {
        "title": "Heart Beep Speed",
        "summary": "Adjusts how often the low-health beep plays (or disables it completely with 'Off').",
        "values": {},
    },
    "cosmetic_menu_speed": {
        "title": "Menu Speed",
        "summary": "Controls how fast the inventory pause menu opens and closes. 'Instant' or 'Fast' makes runs much snappier.",
        "values": {},
    },
    "cosmetic_quickswap": {
        "title": "Quickswap (L / R)",
        "summary": "Lets you cycle equipped inventory items directly using L1 and R1 during gameplay without pausing.",
        "values": {},
    },
    "cosmetic_music": {
        "title": "Background Music",
        "summary": "Toggles the original soundtrack on or off (useful if you use MSU-1 audio packs or prefer your own music).",
        "values": {},
    },
    "cosmetic_msu1_resume": {
        "title": "MSU-1 Resume",
        "summary": "When using MSU-1 music, resumes the track where it left off upon returning to the overworld instead of restarting.",
        "values": {},
    },
    "cosmetic_reduce_flashing": {
        "title": "Reduce Flashing",
        "summary": "Softens harsh screen flashes (Misery Mire lightning, Ether medallion, boss defeats, etc.).",
        "values": {},
    },
    "cosmetic_shuffle_sfx": {
        "title": "Shuffle SFX (Offline)",
        "summary": "Comically randomizes in-game sound effects (available in the Offline engine only).",
        "values": {},
    },
    # Customizer advanced options help entries
    "cust_item.Goal.Required": {
        "title": "Required Triforce Pieces",
        "summary": "Number of Triforce pieces needed to win in Triforce Hunt or make Ganon vulnerable in Ganonhunt. Leave as 'Auto' for the mode default.",
        "values": {},
    },
    "cust_item.require.Lamp": {
        "title": "Require Lamp in Dark Rooms",
        "summary": "When enabled, logic strictly requires the Lamp (rather than Fire Rod) for dark rooms.",
        "values": {},
    },
    "cust_prize.crossWorld": {
        "title": "Cross-World Prizes",
        "summary": "Allows Crystals and Pendants to shuffle freely across Light World and Dark World dungeons.",
        "values": {},
    },
    "cust_prize.shuffleCrystals": {
        "title": "Shuffle Crystals",
        "summary": "Randomizes which dungeons award blue and red crystals.",
        "values": {},
    },
    "cust_prize.shufflePendants": {
        "title": "Shuffle Pendants",
        "summary": "Randomizes which dungeons award the 3 pendants (Courage, Power, Wisdom).",
        "values": {},
    },
    "cust_region.bossNormalLocation": {
        "title": "Bosses Drop Normal Items",
        "summary": "If disabled, dungeon bosses only drop Heart Containers and never progression items.",
        "values": {},
    },
    "cust_region.wildMaps": {
        "title": "Wild Maps",
        "summary": "Allows dungeon Maps to appear in any chest across the world.",
        "values": {},
    },
    "cust_region.wildCompasses": {
        "title": "Wild Compasses",
        "summary": "Allows dungeon Compasses to appear in any chest across the world.",
        "values": {},
    },
    "cust_region.wildKeys": {
        "title": "Wild Small Keys",
        "summary": "Allows Small Keys to appear outside their own dungeon.",
        "values": {},
    },
    "cust_region.wildBigKeys": {
        "title": "Wild Big Keys",
        "summary": "Allows Big Keys to appear anywhere in Hyrule.",
        "values": {},
    },
    "cust_rom.dungeonCount": {
        "title": "Dungeon Chest Counter",
        "summary": "Displays on the HUD how many chests remain unopened inside the current dungeon.",
        "values": {
            "off": "Off: No counter shown.",
            "on": "On: Always visible inside dungeons.",
            "pickup": "Pickup: Appears after collecting that dungeon's Compass.",
        },
    },
    "cust_rom.freeItemMenu": {
        "title": "Free Dungeon Item Menu",
        "summary": "Displays keys, maps, and compass status for all dungeons in the pause menu.",
        "values": {},
    },
    "cust_rom.freeItemText": {
        "title": "Dungeon Item Pickup Text",
        "summary": "When picking up a key, map, or compass, clearly displays which dungeon it belongs to.",
        "values": {},
    },
    "cust_rom.mapOnPickup": {
        "title": "World Map Prizes Require Map",
        "summary": "Hides whether a dungeon holds a Crystal or Pendant on the world map until you find its Map.",
        "values": {},
    },
    "cust_rom.timerMode": {
        "title": "Timer Mode",
        "summary": "Adds an on-screen stopwatch or countdown timer (works with Green/Blue/Red Clocks in the Item Pool).",
        "values": {
            "off": "Off: No HUD timer.",
            "stopwatch": "Stopwatch: Count-up timer.",
            "countdown-ohko": "Countdown OHKO: Reaching 0 activates one-hit KO.",
            "countdown-continue": "Countdown Continue: Informational countdown that continues into negative time.",
            "countdown-stop": "Countdown Stop: Countdown that halts at 0.",
        },
    },
    "cust_rom.timerStart": {
        "title": "Starting Timer Duration",
        "summary": "Initial minutes on the clock when using a Countdown mode.",
        "values": {},
    },
    "cust_rom.rupeeBow": {
        "title": "Rupee Bow",
        "summary": "Enables the rupee-spending bow (Retro style) without changing the rest of the world rules.",
        "values": {},
    },
    "cust_rom.genericKeys": {
        "title": "Generic (Universal) Keys",
        "summary": "Every small key can unlock any locked door in any dungeon.",
        "values": {},
    },
    "cust_spoil.BootsLocation": {
        "title": "Pegasus Boots Hint",
        "summary": "Adds a hint indicating which region holds the Pegasus Boots.",
        "values": {},
    },
    "cust_glitches": {
        "title": "Custom Glitches (Customizer)",
        "summary": "Lets you individually toggle exactly which glitches the randomizer logic may assume, without enabling an entire preset block like OWG or Major Glitches.",
        "values": {},
    },
}

OPTIONS_HELP_ES: dict[str, dict[str, Any]] = {
    "world_state": {
        "title": "Estado del Mundo (World State)",
        "summary": "Define las reglas iniciales de Hyrule, el prólogo y la estructura entre el Mundo de la Luz y el Mundo Oscuro.",
        "values": {
            "standard": "Standard: Mantiene el prólogo original de rescatar a Zelda en el Castillo de Hyrule y llevarla al Santuario. Tu tío siempre te dará un arma o ítem útil para superar el prólogo y tendrás un cono de luz en las alcantarillas sin necesidad de lámpara.",
            "open": "Open: Empiezas como si el prólogo ya estuviera completado (Zelda rescatada). Puedes iniciar en la Casa de Link o el Santuario y explorar Hyrule libremente; los cofres del castillo siguen cerrados.",
            "inverted": "Inverted: Empiezas en el Mundo Oscuro y debes llegar al Mundo de la Luz para vencer a Ganon. Los portales van de Oscuro a Luz, el Espejo va de Luz a Oscuro, la Torre de Ganon y la de Agahnim intercambian sitio, y sin la Perla Lunar eres conejo en el Mundo de la Luz. Recomendado para jugadores con experiencia.",
            "retro": "Retro: Homenaje al Zelda original de NES. Los arcos disparan usando rupias (tras comprar el carcaj de 80 rupias en una tienda), las llaves pequeñas son universales (y comprables en tiendas) y 5 cuevas aleatorias son 'Take-Any' (Corazón/Poción o mejora de Espada).",
        },
    },
    "glitches": {
        "title": "Glitches Requeridos (Glitches Required)",
        "summary": "Indica qué nivel de glitches puede exigir la lógica del randomizer para completar la partida.",
        "values": {
            "none": "None: No requiere conocer ni usar ningún glitch. Toda la partida se completa de forma legal.",
            "overworld_glitches": "Overworld Glitches (OWG): Requiere glitches del mapa exterior (clips con Botas, clips de Espejo, Dungeon Bunny Revival, Super Bunny, Surfing Bunny, Water Walk) y glitches menores.",
            "hybrid_major_glitches": "Hybrid Major Glitches (HMG): Todo lo de OWG más clips en interiores sin botas (incluyendo clips de 1 frame) y reglas de mundos falsos.",
            "major_glitches": "Major Glitches: Todo lo anterior más Fake Flutes, screenwraps y clips avanzados sin botas en exterior e interior.",
            "no_logic": "No Logic: Sin lógica alguna. Los ítems pueden aparecer en cualquier sitio; normalmente requiere glitches mayores avanzados y en casos raros podría ser imposible.",
        },
    },
    "item_placement": {
        "title": "Colocación de Ítems (Item Placement)",
        "summary": "Controla lo rebuscadas o exigentes que pueden ser las ubicaciones de los ítems de progreso.",
        "values": {
            "basic": "Basic: Pensado para jugadores nuevos o partidas relajadas. Evita ubicaciones muy oscuras o técnicas (como Bumper Cave sin Gancho) y garantiza mejoras de espada/defensa razonables para mazmorras tardías.",
            "advanced": "Advanced: Pensado para jugadores con experiencia. Maximiza las ubicaciones válidas sin glitches (por ejemplo, salas oscuras con antorchas pueden requerir Vara de Fuego en lugar de Lámpara).",
        },
    },
    "accessibility": {
        "title": "Accesibilidad (Accessibility)",
        "summary": "Garantiza cuántos ítems o cofres del mapa deben ser alcanzables según la lógica.",
        "values": {
            "items": "100% Inventory: Garantiza que todos los ítems de inventario se puedan conseguir, aunque alguna llave no esencial pueda quedar bloqueada si usas llaves de forma ineficiente.",
            "locations": "100% Locations: Garantiza que las 216 ubicaciones del juego se puedan abrir siempre, sin importar en qué orden gastes las llaves (p. ej. una Gran Llave nunca estará dentro de su propio Gran Cofre).",
            "none": "Not Guaranteed (Beatable Only): Solo garantiza que se puede vencer el objetivo final. Puedes quedarte sin acceso a ítems o mazmorras que no sean obligatorios.",
        },
    },
    "hints": {
        "title": "Pistas (Hints)",
        "summary": "Activa o desactiva las pistas útiles en las baldosas telepáticas repartidas por Hyrule (sobre ubicaciones de ítems clave o zonas sin ítems importantes).",
        "values": {
            "on": "On: Las baldosas telepáticas muestran pistas de la semilla actual.",
            "off": "Off: Las baldosas muestran mensajes humorísticos o sin pistas de la partida.",
        },
    },
    "spoilers": {
        "title": "Spoilers (Spoiler Log)",
        "summary": "Determina si se genera y guarda el registro de soluciones (dónde está cada ítem) junto a la semilla.",
        "values": {
            "on": "On: Incluye el Spoiler Log completo (puedes consultarlo en la pestaña Historial si te atascas).",
            "off": "Off: No se genera Spoiler Log.",
            "generate": "Generate: Permite generar el spoiler tras terminar o bajo demanda.",
            "mystery": "Mystery: Oculta las reglas y el spoiler para partidas sorpresa.",
        },
    },
    "tournament": {
        "title": "Modo Race / Torneo",
        "summary": "Configura la ROM como partida competitiva (Race ROM).",
        "values": {
            "false": "No: Semilla normal con acceso a opciones estándar y spoiler según configuración.",
            "true": "Sí: Oculta el Spoiler Log y activa las reglas estándar de carrera competitiva.",
        },
    },
    "allow_quickswap": {
        "title": "Permitir Quickswap (ROM)",
        "summary": "Permite cambiar rápidamente de ítem equipado en juego pulsando L y R sin abrir el menú de pausa.",
        "values": {
            "true": "Sí: Permite usar Quickswap (L/R) en la ROM generada.",
            "false": "No: Deshabilita el soporte de Quickswap en la semilla.",
        },
    },
    "pseudoboots": {
        "title": "Pseudo Boots",
        "summary": "Permite correr como si tuvieras las Botas de Pegaso desde el inicio (sin contar lógicamente como tener el ítem para embestir árboles/estanterías hasta conseguirlas).",
        "values": {
            "false": "No: Comportamiento clásico.",
            "true": "Sí: Permite esprintar sin tener todavía las Botas de Pegaso.",
        },
    },
    "goal": {
        "title": "Objetivo (Goal)",
        "summary": "Condición de victoria necesaria para completar la semilla.",
        "values": {
            "ganon": "Defeat Ganon: Debes completar la Torre de Ganon (con los cristales configurados) y derrotar a Ganon.",
            "fast_ganon": "Fast Ganon: Solo necesitas derrotar a Ganon con los cristales requeridos; el agujero de la Pirámide está abierto sin necesidad de subir la Torre de Ganon.",
            "dungeons": "All Dungeons: Requiere completar todas las mazmorras del juego (los 3 colgantes, los 7 cristales, Torre de Agahnim y Torre de Ganon).",
            "pedestal": "Master Sword Pedestal: Reúne los 3 colgantes y saca la Trifuerza del Pedestal de la Espada Maestra en el Bosque Perdido.",
            "triforce-hunt": "Triforce Pieces: Recoge 20 de las 30 piezas de la Trifuerza repartidas por Hyrule y llévaselas a Murahdahla junto al Castillo de Hyrule.",
            "ganonhunt": "Ganonhunt: Recoge 40 de las 50 piezas de la Trifuerza para volver vulnerable a Ganon y luego derrótalo (el agujero de la Pirámide empieza abierto).",
            "completionist": "Completionist: Consigue todos los ítems y completa absolutamente todas las mazmorras.",
        },
    },
    "tower_open": {
        "title": "Cristales Torre de Ganon (Open Tower)",
        "summary": "Número de cristales necesarios para romper el sello y entrar en la Torre de Ganon.",
        "values": {
            "0": "0 (Ninguno): La Torre de Ganon está abierta desde el principio.",
            "random": "Random: El juego elige un número aleatorio del 0 al 7 y lo indica en un cartel frente a la Torre (o Castillo en Inverted).",
        },
    },
    "ganon_open": {
        "title": "Cristales para Ganon (Ganon Vulnerable)",
        "summary": "Número de cristales necesarios para poder dañar y derrotar a Ganon en la Pirámide.",
        "values": {
            "0": "0 (Ninguno): Ganon es vulnerable en cuanto llegues hasta él.",
            "random": "Random: Número aleatorio del 0 al 7 indicado en un cartel en la Pirámide (o Castillo en Inverted).",
        },
    },
    "dungeon_items": {
        "title": "Ítems de Mazmorra (Dungeon Item Shuffle)",
        "summary": "Decide si Mapas, Brújulas, Llaves Pequeñas y Grandes Llaves se quedan en su mazmorra o se mezclan por todo Hyrule.",
        "values": {
            "standard": "Standard: Todos los ítems de mazmorra se quedan dentro de su propia mazmorra (mezclados entre sus cofres).",
            "mc": "MC Shuffle: Mapas y Brújulas pueden aparecer en cualquier parte del mundo. Las llaves siguen en su mazmorra.",
            "mcs": "MCS Shuffle: Mapas, Brújulas y Llaves Pequeñas se mezclan por todo Hyrule. Las Grandes Llaves siguen en su mazmorra.",
            "full": "Full Shuffle (Keysanity): Mapas, Brújulas, Llaves Pequeñas y Grandes Llaves se mezclan por todo el mundo. Además, el mapa del mundo no muestra premios de mazmorra hasta conseguir su mapa.",
        },
    },
    "entrance_shuffle": {
        "title": "Entrance Shuffle",
        "summary": "Mezcla a dónde llevan las puertas, cuevas, agujeros y entradas de mazmorra. Las transiciones de pantalla del mapa exterior no cambian.",
        "values": {
            "none": "None: Todas las entradas llevan a su lugar original.",
            "simple": "Simple: Agrupa entradas por tipo (mazmorras de 1 entrada juntas, de 4 entradas juntas, cuevas simples juntas, cuevas dobles juntas, Montaña de la Muerte en su zona).",
            "restricted": "Restricted: Como Simple, pero todas las entradas que NO son mazmorras (incluyendo Montaña de la Muerte) se mezclan todas entre sí.",
            "full": "Full: Todas las mazmorras y cuevas se mezclan entre sí, manteniendo emparejadas entrada/salida y dentro del mismo mundo.",
            "crossed": "Crossed: Como Full, pero las cuevas/mazmorras con varias entradas pueden conectar el Mundo de la Luz con el Mundo Oscuro.",
            "insanity": "Insanity: Como Crossed, pero desacopla las salidas (salir por donde entraste puede llevarte a otro punto distinto del mapa) y desacopla los agujeros.",
        },
    },
    "__door_shuffle": {
        "title": "Door Shuffle (Exclusivo Motor Offline)",
        "summary": "Solo aplica cuando generas semillas con el motor Offline (ALttPDoorRandomizer). Mezcla las puertas y pasillos internos dentro de las mazmorras.",
        "values": {
            "vanilla": "Vanilla (Normal): Distribución interna original de las salas de cada mazmorra.",
            "basic": "Basic: Mezcla las habitaciones y puertas dentro de cada mazmorra individual.",
            "partitioned": "Partitioned: Mezcla puertas agrupando mazmorras en bloques.",
            "crossed": "Crossed: Las puertas de una mazmorra pueden conectar directamente con salas de otras mazmorras distintas.",
        },
    },
    "weapons": {
        "title": "Espadas (Swords / Weapons)",
        "summary": "Controla dónde aparecen las 4 espadas progresivas (o si se eliminan por completo).",
        "values": {
            "randomized": "Randomized: Las 4 espadas se mezclan por todo Hyrule. En modo Standard el tío siempre da un arma o herramienta útil.",
            "assured": "Assured: Empiezas la partida ya equipado con la primera espada.",
            "vanilla": "Vanilla: Las 4 espadas permanecen en sus ubicaciones originales (Tío, Pedestal, Herreros y Hada de la Pirámide).",
            "swordless": "Swordless: Todas las espadas se eliminan y sustituyen por 20 rupias. Ganon y la barrera de Agahnim se rompen con el Martillo, las cortinas están abiertas y los medallones se activan con Martillo/Libro.",
        },
    },
    "item_pool": {
        "title": "Item Pool (Cantidad de mejoras)",
        "summary": "Ajusta la dificultad reduciendo los corazones máximos, armaduras, espadas, escudos y mejoras de capacidad disponibles en la partida.",
        "values": {
            "normal": "Normal: Hasta 20 corazones, Malla Roja, Espada Dorada, Escudo Espejo y Flechas de Plata.",
            "hard": "Hard: Máximo 14 corazones, solo Malla Verde, Espada Templada, Escudo de Fuego, sin mejoras de bombas/flechas y sin Flechas de Plata (salvo Swordless).",
            "expert": "Expert: Máximo 8 corazones, solo Malla Verde, Espada Maestra y Escudo de Luchador.",
            "crowd_control": "Crowd Control: Pool adaptado para partidas interactivas con Crowd Control.",
        },
    },
    "item_functionality": {
        "title": "Item Functionality (Efectividad de objetos)",
        "summary": "Reduce la potencia de pociones, hadas, capa, polvos mágicos y consumibles para aumentar el reto.",
        "values": {
            "normal": "Normal: Pociones curan 20 corazones / 100% magia, la Red atrapa hadas, Polvo en Burbujas da hada.",
            "hard": "Hard: Pociones curan 7 corazones / 50% magia, la Red NO atrapa hadas, la Capa consume el doble de magia y el Escudo no bloquea láseres.",
            "expert": "Expert: Pociones curan 4 corazones / 25% magia, sin hadas en red y mayor consumo mágico.",
        },
    },
    "boss_shuffle": {
        "title": "Boss Shuffle (Enemizer)",
        "summary": "Aleatoriza qué jefe aparece al final de cada mazmorra (excepto ambos Agahnim y Ganon).",
        "values": {
            "none": "None: Todos los jefes permanecen en su mazmorra original.",
            "simple": "Simple: Mezcla todos los jefes originales incluyendo los 3 combates repetidos de la Torre de Ganon (Armos, Lanmolas y Moldorm aparecen dos veces).",
            "full": "Full: Como Simple, pero los 3 jefes que se repiten se eligen al azar.",
            "random": "Random: Cada mazmorra recibe un jefe completamente aleatorio (un jefe puede salir varias veces o no salir ninguna).",
        },
    },
    "enemy_shuffle": {
        "title": "Enemy Shuffle (Enemizer)",
        "summary": "Mezcla los enemigos normales en salas y mazmorras respetando que las salas obligatorias siempre se puedan limpiar.",
        "values": {
            "none": "None: Enemigos en sus posiciones originales.",
            "shuffled": "Shuffled: Enemigos aleatorios en salas. Los ladrones se pueden matar; arbustos y baldosas voladoras no cambian.",
            "random": "Random: Como Shuffled, pero además aleatoriza enemigos bajo arbustos, patrones de baldosas y el 50% de los ladrones pueden ser invencibles.",
        },
    },
    "enemy_damage": {
        "title": "Daño de Enemigos (Enemy Damage)",
        "summary": "Modifica cuánto daño hacen los ataques enemigos.",
        "values": {
            "default": "Default: Daño original del juego.",
            "shuffled": "Shuffled: Intercambia las tablas de daño entre enemigos.",
            "random": "Random: Asigna daños aleatorios (incluyendo posibles golpes letales en enemigos inesperados).",
        },
    },
    "enemy_health": {
        "title": "Vida de Enemigos (Enemy Health)",
        "summary": "Modifica los puntos de vida de los enemigos normales.",
        "values": {
            "default": "Default: Vida original.",
            "easy": "Easy: Enemigos con menos vida (1–4 HP).",
            "hard": "Hard: Enemigos más resistentes (2–15 HP).",
            "expert": "Expert: Enemigos muy resistentes (2–30 HP).",
        },
    },
    "pot_shuffle": {
        "title": "Pot Shuffle",
        "summary": "Mezcla las posiciones de los objetos ocultos bajo vasijas dentro de cada habitación (botones, llaves, hadas, corazones, etc.).",
        "values": {
            "off": "Off: Las vasijas conservan su contenido original.",
            "on": "On: El contenido de las vasijas se mezcla dentro de la misma sala.",
        },
    },
    "cosmetic_heart_color": {
        "title": "Color de Corazones",
        "summary": "Cambia el color de los corazones del HUD superior (Rojo, Azul, Verde o Amarillo). También puedes elegir que se seleccione al azar entre tus favoritos en cada semilla.",
        "values": {},
    },
    "cosmetic_heart_speed": {
        "title": "Pitido de Vida Baja",
        "summary": "Ajusta cada cuánto suena el aviso de poca vida (o lo apaga por completo con 'Apagado').",
        "values": {},
    },
    "cosmetic_menu_speed": {
        "title": "Velocidad de Menú",
        "summary": "Controla lo rápido que se abre y cierra el menú de inventario. 'Instantáneo' o 'Rápido' agilizan muchísimo las partidas.",
        "values": {},
    },
    "cosmetic_quickswap": {
        "title": "Quickswap (L / R)",
        "summary": "Te permite rotar entre los objetos del inventario directamente con los gatillos L1 y R1 durante la partida sin pausar.",
        "values": {},
    },
    "cosmetic_music": {
        "title": "Música de Fondo",
        "summary": "Activa o silencia la banda sonora original (útil si usas packs de audio MSU-1 o quieres escuchar tu propia música).",
        "values": {},
    },
    "cosmetic_msu1_resume": {
        "title": "MSU-1 Resume",
        "summary": "Si usas música MSU-1, reanuda la pista donde se quedó al volver al mapa exterior en vez de reiniciarla.",
        "values": {},
    },
    "cosmetic_reduce_flashing": {
        "title": "Reducir Parpadeos",
        "summary": "Suaviza los destellos fuertes de pantalla (rayos de Misery Mire, medallón Ether, derrota de jefes, etc.).",
        "values": {},
    },
    "cosmetic_shuffle_sfx": {
        "title": "Shuffle SFX (Offline)",
        "summary": "Mezcla de forma cómica los efectos de sonido del juego (solo disponible en el motor Offline).",
        "values": {},
    },
    "cust_item.Goal.Required": {
        "title": "Piezas de Trifuerza Requeridas",
        "summary": "Número de piezas de Trifuerza necesarias para ganar en Triforce Hunt o volver vulnerable a Ganon en Ganonhunt. Déjalo en 'Auto' para usar el valor estándar del modo.",
        "values": {},
    },
    "cust_item.require.Lamp": {
        "title": "Requerir Lámpara en salas oscuras",
        "summary": "Si está activo, la lógica exige tener la Lámpara (y no solo Vara de Fuego) para salas oscuras.",
        "values": {},
    },
    "cust_prize.crossWorld": {
        "title": "Premios entre mundos (Cross-World Prizes)",
        "summary": "Permite que Cristales y Colgantes se mezclen libremente entre mazmorras del Mundo de la Luz y del Mundo Oscuro.",
        "values": {},
    },
    "cust_prize.shuffleCrystals": {
        "title": "Mezclar Cristales",
        "summary": "Aleatoriza qué mazmorras otorgan los cristales azules y rojos.",
        "values": {},
    },
    "cust_prize.shufflePendants": {
        "title": "Mezclar Colgantes",
        "summary": "Aleatoriza qué mazmorras otorgan los 3 colgantes (Valor, Poder, Sabiduría).",
        "values": {},
    },
    "cust_region.bossNormalLocation": {
        "title": "Jefes sueltan ítems normales",
        "summary": "Si se desactiva, los jefes de mazmorra solo sueltan contenedores de corazón y no ítems de progreso.",
        "values": {},
    },
    "cust_region.wildMaps": {
        "title": "Mapas Salvajes (Wild Maps)",
        "summary": "Permite que los Mapas de mazmorra aparezcan en cualquier cofre del mundo.",
        "values": {},
    },
    "cust_region.wildCompasses": {
        "title": "Brújulas Salvajes (Wild Compasses)",
        "summary": "Permite que las Brújulas aparezcan en cualquier cofre del mundo.",
        "values": {},
    },
    "cust_region.wildKeys": {
        "title": "Llaves Pequeñas Salvajes (Wild Small Keys)",
        "summary": "Permite que las Llaves Pequeñas aparezcan fuera de su propia mazmorra.",
        "values": {},
    },
    "cust_region.wildBigKeys": {
        "title": "Grandes Llaves Salvajes (Wild Big Keys)",
        "summary": "Permite que las Grandes Llaves aparezcan en cualquier parte de Hyrule.",
        "values": {},
    },
    "cust_rom.dungeonCount": {
        "title": "Contador de cofres de mazmorra",
        "summary": "Muestra en el HUD cuántos cofres quedan por abrir dentro de la mazmorra actual.",
        "values": {
            "off": "Off: No muestra contador.",
            "on": "On: Siempre visible dentro de mazmorras.",
            "pickup": "Pickup: Aparece tras recoger la Brújula de esa mazmorra.",
        },
    },
    "cust_rom.freeItemMenu": {
        "title": "Menú de ítems de mazmorra libre",
        "summary": "Muestra en el menú de pausa el estado de llaves, mapas y brújulas de todas las mazmorras.",
        "values": {},
    },
    "cust_rom.freeItemText": {
        "title": "Texto de mazmorra al recoger",
        "summary": "Al abrir un cofre con llave, mapa o brújula, indica claramente a qué mazmorra pertenece.",
        "values": {},
    },
    "cust_rom.mapOnPickup": {
        "title": "Premios en mapa solo con Mapa",
        "summary": "Oculta si una mazmorra tiene Cristal o Colgante en el mapa exterior hasta que consigues su Mapa.",
        "values": {},
    },
    "cust_rom.timerMode": {
        "title": "Modo de Temporizador (Timer)",
        "summary": "Añade un cronómetro o cuenta atrás en pantalla (compatible con Relojes Verdes/Azules/Rojos del Item Pool).",
        "values": {
            "off": "Off: Sin temporizador en HUD.",
            "stopwatch": "Stopwatch: Cronómetro ascendente.",
            "countdown-ohko": "Countdown OHKO: Al llegar a 0 mueres de un golpe.",
            "countdown-continue": "Countdown Continue: Cuenta atrás informativa que sigue en negativo.",
            "countdown-stop": "Countdown Stop: Cuenta atrás que se detiene al llegar a 0.",
        },
    },
    "cust_rom.timerStart": {
        "title": "Tiempo inicial del temporizador",
        "summary": "Minutos iniciales cuando usas un modo Countdown.",
        "values": {},
    },
    "cust_rom.rupeeBow": {
        "title": "Arco con Rupias (Rupee Bow)",
        "summary": "Activa el arco que dispara gastando rupias (estilo Retro) sin cambiar el resto de reglas del mundo.",
        "values": {},
    },
    "cust_rom.genericKeys": {
        "title": "Llaves Universales (Generic Keys)",
        "summary": "Todas las llaves pequeñas sirven para abrir cualquier puerta cerrada de cualquier mazmorra.",
        "values": {},
    },
    "cust_spoil.BootsLocation": {
        "title": "Pista de ubicación de Botas",
        "summary": "Añade una pista indicando en qué zona están escondidas las Botas de Pegaso.",
        "values": {},
    },
    "cust_glitches": {
        "title": "Glitches Personalizados (Customizer)",
        "summary": "Permite activar individualmente exactamente qué trucos/glitches puede asumir la lógica del randomizer sin tener que activar un bloque completo como OWG o Major Glitches.",
        "values": {},
    },
}

OPTIONS_HELP = OPTIONS_HELP_EN


def get_options_help(lang: str = "en") -> dict[str, dict[str, Any]]:
    """Return contextual option explanations in the requested language."""
    return OPTIONS_HELP_ES if normalize_lang(lang) == "es" else OPTIONS_HELP_EN
