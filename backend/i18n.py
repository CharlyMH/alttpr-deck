"""Lightweight backend internationalization (English default, Spanish supported)."""

from __future__ import annotations

SUPPORTED_LANGUAGES = ("en", "es")
DEFAULT_LANGUAGE = "en"


def normalize_lang(lang: str | None) -> str:
    """Normalize any locale/language code to 'en' or 'es' (defaulting to 'en')."""
    if not lang:
        return DEFAULT_LANGUAGE
    code = str(lang).strip().lower().split("-")[0].split("_")[0]
    return code if code in SUPPORTED_LANGUAGES else DEFAULT_LANGUAGE


MESSAGES: dict[str, dict[str, str]] = {
    "en": {
        # ROM & base validation
        "base_rom_not_found": (
            "No valid Zelda: A Link to the Past base ROM found "
            "(JP 1.0, MD5 03a63945398191337e896e5771f77173)."
        ),
        # Generation & progress
        "gen_preparing": "Preparing generation of {count} seed(s)...",
        "gen_step": "Generating seed {current} of {total} (Sprite: {sprite}, Hearts: {heart_color})...",
        "err_alttpr_online": "Error contacting alttpr.com: {error}",
        "err_online_and_offline_unavailable": (
            "alttpr.com did not respond ({error}) and the offline engine is not installed."
        ),
        "err_daily": "Could not fetch today's Daily Challenge: {error}",
        "err_retrieve_hash": "Could not download seed: {error}",
        "err_spoiler_unavailable": "Spoiler log is not available for this seed.",
        "err_tracker_not_installed": "ALTTPR Community Tracker is not installed.",
        # Offline engine
        "offline_not_installed": "ALttPDoorRandomizer is not installed in {path}",
        "offline_gen_failed": "Offline seed generation failed (exit {code}): {detail}",
        "offline_no_sfc": "Offline generator finished without producing an .sfc ROM file.\n{stdout}\n{stderr}",
        # RetroArch launcher
        "ra_missing": "RetroArch installation not found (neither Flatpak org.libretro.RetroArch nor native).",
        "ra_no_core": "No compatible SNES Libretro core found (bsnes_mercury, bsnes, or snes9x).",
        "ra_rom_missing": "ROM file does not exist: {path}",
        "ra_already_running": "RetroArch is already running. Close it before launching another game.",
        # SNI
        "sni_binary_missing": "SNI binary not found in {path}",
        # Offline door shuffle labels
        "door_vanilla": "Vanilla (Normal)",
        "door_basic": "Basic (Within each dungeon)",
        "door_partitioned": "Partitioned",
        "door_crossed": "Crossed (Between dungeons)",
        # Tracker mobile keep-awake & touch tagger widgets
        "tracker_awake_title": "Prevent mobile screen from turning off",
        "tracker_awake_off": "☀ Keep screen on",
        "tracker_awake_on": "☀ Screen awake",
        "tracker_tag_title": "Tap map locations to tag seen items",
        "tracker_tag_off": "📌 Tag item",
        "tracker_tag_on": "📌 Tagging: ON",
        "tracker_picker_clear": "Clear",
        "tracker_picker_close": "Close",
        "tracker_picker_hint": "Tap an item to place on map (or pick a peekable spot):",
        "tracker_dun_btn": "🏰 Dungeons",
        "tracker_dun_title": "Live Dungeon Interior Chest Tracker",
        "tracker_dun_autofollow": "📍 Auto-follow",
        "tracker_dun_remaining": "Remaining only",
        "tracker_dun_all": "Show all",
        "tracker_dun_map": "Map",
        "tracker_dun_compass": "Compass",
        "tracker_dun_bigkey": "Big Key",
        "tracker_dun_keys": "Keys",
        "tracker_dun_live_here": "HERE",
        "tracker_dun_all_cleared": "All chests in this dungeon are cleared!",
        "tracker_dun_manual_hint": "Auto-tracked live via SNI · Tap any chest/room to toggle manually",
        "tracker_dun_view_map": "🗺 Map",
        "tracker_dun_view_list": "📋 List",
        "tracker_red_hide": "👁 Hide red",
        "tracker_red_show": "👁 Show red",
        "tracker_layout_emo": "🎨 Classic",
        "tracker_layout_classic": "🎨 EmoView",
        "tracker_saved": "💾 Saved",
        "tracker_saving": "💾 Saving...",
        "tracker_reset_btn": "🗑 Reset",
        "tracker_reset_confirm": "Reset all tracker progress, manual checks, and map notes for this seed?",
        "tracker_boss_title": "Select Boss",
        "tracker_boss_defeated": "Mark defeated",
        "tracker_boss_undefeated": "Mark alive",
        "tracker_boss_unknown": "Unknown (?)",
        "tracker_legend_green": "Available",
        "tracker_legend_blue": "Peek only",
        "tracker_legend_yellow": "Out of logic",
        "tracker_legend_orange": "Partial dungeon",
        "tracker_legend_nobombs": "Need bombs (0)",
        "tracker_legend_boss_unk": "Unknown boss",
        "tracker_room_dark": "🌑 Dark room",
        "tracker_room_zoom_hint": "Tap any room to zoom in high-res · Tap chest pins to toggle",
        "tracker_dun_keydrops": "Pot / Enemy Keys",
        "tracker_keydrop_pot": "Hidden under pot",
        "tracker_keydrop_enemy": "Enemy key drop",
        # Safe updater component names
        "upd_name_online": "alttpr.com Schema & Sprites",
        "upd_name_offline": "Offline Engine (ALttPDoorRandomizer)",
        "upd_name_tracker": "ALTTPR Community Tracker (Dunka)",
        "upd_name_sni": "Auto-Tracker Bridge (SNI)",
        "upd_ver_initial": "initial",
        "upd_ver_unknown": "unknown",
        # Safe updater validators
        "val_offline_missing_script": "DungeonRandomizer.py was not found in the new version.",
        "val_offline_help_error": "Error running DungeonRandomizer.py --help: {error}",
        "val_offline_startup_failed": (
            "The new version failed to start (possible new dependency or breaking change): {detail}"
        ),
        "val_offline_missing_flags": (
            "Breaking change detected in ALttPDoorRandomizer CLI flags. "
            "Missing flags required by ALTTPR Deck: {flags}"
        ),
        "val_offline_ok": "Compatible: starts cleanly and preserves all required CLI flags.",
        "val_tracker_missing_file": "Expected file missing in Community Tracker: {file}",
        "val_tracker_autot_broken": (
            "Breaking change in js/autot.js: WebSocket connection hook changed and the LAN patch no longer matches."
        ),
        "val_tracker_url_broken": (
            "Breaking change in js/index.js: URL flags format (?f=...) changed; "
            "the tracker URL/QR generator needs an update."
        ),
        "val_tracker_html_broken": "Unexpected change in tracker.html structure.",
        "val_tracker_ok": "Compatible: preserves the LAN WebSocket hook and URL flag format.",
        "val_schema_invalid": "Response from alttpr.com/randomizer/settings is not a valid JSON object.",
        "val_schema_missing": "alttpr.com removed or renamed categories used by the app: {keys}",
        "val_schema_new_keys": "Compatible, but alttpr.com added new categories not yet in the UI: {keys}",
        "val_schema_ok": "Schema is 100% compatible.",
        "val_sni_missing_bin": "Executable 'sni' binary was not found in the downloaded archive.",
        "val_sni_crashed": "The new SNI binary exited unexpectedly (exit {code}).",
        "val_sni_ok": "Compatible: SNI binary starts and responds to the USB2SNES WebSocket protocol.",
        "val_sni_no_response": "The new SNI binary did not respond to USB2SNES on the test port.",
        "val_sni_no_asset": "Could not find a compatible SNI release archive for this OS.",
        # Safe updater execution messages
        "upd_online_connect_err": "Could not connect to alttpr.com: {error}",
        "upd_online_blocked": (
            "Update skipped to prevent breaking the app: {reason}. "
            "Check for a newer ALTTPR Deck release or open an issue on GitHub."
        ),
        "upd_online_warn": (
            "Cache and {count} sprites updated, BUT alttpr.com added new categories ({keys}). "
            "Everything keeps working; update ALTTPR Deck when UI support is added."
        ),
        "upd_online_ok": "Official schema and {count} sprites updated successfully.",
        "upd_conn_err": "Connection error: {error}",
        "upd_already_latest": "Already on the latest version ({version}).",
        "upd_offline_blocked": (
            "NOT updated to protect your installation ({version}): {reason} "
            "Your current version remains untouched; check for an ALTTPR Deck update."
        ),
        "upd_offline_ok": "Updated to {version} ({commit_msg}). {reason}",
        "upd_offline_err": "Error updating offline engine: {error}",
        "upd_tracker_blocked": (
            "NOT updated to protect your tracker ({version}): {reason} "
            "Your current version remains untouched; check for an ALTTPR Deck update."
        ),
        "upd_tracker_ok": "Updated to {version} ({commit_msg}). {reason}",
        "upd_tracker_err": "Error updating tracker: {error}",
        "upd_sni_blocked": (
            "NOT updated ({version}): {reason} Your current SNI keeps working unchanged."
        ),
        "upd_sni_ok": "SNI updated to {version}. {reason}",
        "upd_sni_err": "Error updating SNI: {error}",
    },
    "es": {
        # ROM & base validation
        "base_rom_not_found": (
            "No se encontró una ROM base válida de Zelda: A Link to the Past "
            "(JP 1.0, MD5 03a63945398191337e896e5771f77173)."
        ),
        # Generation & progress
        "gen_preparing": "Preparando generación de {count} semilla(s)...",
        "gen_step": "Generando semilla {current} de {total} (Sprite: {sprite}, Corazones: {heart_color})...",
        "err_alttpr_online": "Error con alttpr.com: {error}",
        "err_online_and_offline_unavailable": (
            "alttpr.com no respondió ({error}) y el motor offline no está disponible."
        ),
        "err_daily": "No se pudo obtener la Daily: {error}",
        "err_retrieve_hash": "No se pudo descargar la semilla: {error}",
        "err_spoiler_unavailable": "Spoiler log no disponible para esta semilla.",
        "err_tracker_not_installed": "Community Tracker no instalado.",
        # Offline engine
        "offline_not_installed": "ALttPDoorRandomizer no está instalado en {path}",
        "offline_gen_failed": "Error generando semilla offline (exit {code}): {detail}",
        "offline_no_sfc": "El generador offline terminó sin producir archivo .sfc.\n{stdout}\n{stderr}",
        # RetroArch launcher
        "ra_missing": "No se encontró RetroArch instalado (ni Flatpak org.libretro.RetroArch ni nativo).",
        "ra_no_core": "No se encontró ningún core de SNES compatible (bsnes_mercury, bsnes o snes9x) en RetroArch.",
        "ra_rom_missing": "La ROM no existe: {path}",
        "ra_already_running": "RetroArch ya está ejecutándose. Ciérralo antes de abrir otra partida.",
        # SNI
        "sni_binary_missing": "Binario de SNI no encontrado en {path}",
        # Offline door shuffle labels
        "door_vanilla": "Vanilla (Normal)",
        "door_basic": "Basic (Dentro de cada mazmorra)",
        "door_partitioned": "Partitioned",
        "door_crossed": "Crossed (Entre mazmorras)",
        # Tracker mobile keep-awake & touch tagger widgets
        "tracker_awake_title": "Evita que se apague la pantalla del móvil",
        "tracker_awake_off": "☀ Mantener pantalla",
        "tracker_awake_on": "☀ Pantalla activa",
        "tracker_tag_title": "Toca ubicaciones del mapa para marcar objetos vistos",
        "tracker_tag_off": "📌 Marcar objeto",
        "tracker_tag_on": "📌 Marcando: ON",
        "tracker_picker_clear": "Limpiar",
        "tracker_picker_close": "Cerrar",
        "tracker_picker_hint": "Elige un objeto para mostrar en el mapa (o cambia de ubicación visible):",
        "tracker_dun_btn": "🏰 Mazmorras",
        "tracker_dun_title": "Cofres del interior de mazmorras (en vivo)",
        "tracker_dun_autofollow": "📍 Seguir",
        "tracker_dun_remaining": "Solo pendientes",
        "tracker_dun_all": "Ver todos",
        "tracker_dun_map": "Mapa",
        "tracker_dun_compass": "Brújula",
        "tracker_dun_bigkey": "Gran Llave",
        "tracker_dun_keys": "Llaves",
        "tracker_dun_live_here": "AQUÍ",
        "tracker_dun_all_cleared": "¡Todos los cofres de esta mazmorra completados!",
        "tracker_dun_manual_hint": "Auto-track en vivo por SNI · Toca cualquier cofre/sala para marcar a mano",
        "tracker_dun_view_map": "🗺 Mapa",
        "tracker_dun_view_list": "📋 Lista",
        "tracker_red_hide": "👁 Ocultar rojos",
        "tracker_red_show": "👁 Ver rojos",
        "tracker_layout_emo": "🎨 Clásica",
        "tracker_layout_classic": "🎨 EmoView",
        "tracker_saved": "💾 Guardado",
        "tracker_saving": "💾 Guardando...",
        "tracker_reset_btn": "🗑 Reiniciar",
        "tracker_reset_confirm": "¿Reiniciar todo el progreso del tracker, checks manuales y notas del mapa de esta semilla?",
        "tracker_boss_title": "Elegir Boss",
        "tracker_boss_defeated": "Marcar derrotado",
        "tracker_boss_undefeated": "Marcar vivo",
        "tracker_boss_unknown": "Desconocido (?)",
        "tracker_legend_green": "Disponible",
        "tracker_legend_blue": "Solo ver",
        "tracker_legend_yellow": "Sin lógica",
        "tracker_legend_orange": "Mazmorra incompleta",
        "tracker_legend_nobombs": "Sin bombas (0)",
        "tracker_legend_boss_unk": "Boss desconocido",
        "tracker_room_dark": "🌑 Sala oscura",
        "tracker_room_zoom_hint": "Toca una sala para ampliarla en alta resolución · Toca los pines para marcar",
        "tracker_dun_keydrops": "Llaves ocultas / Enemigos",
        "tracker_keydrop_pot": "Llave oculta en jarra",
        "tracker_keydrop_enemy": "Llave de enemigo",
        # Safe updater component names
        "upd_name_online": "Esquema y Sprites de alttpr.com",
        "upd_name_offline": "Motor Offline (ALttPDoorRandomizer)",
        "upd_name_tracker": "ALTTPR Community Tracker (Dunka)",
        "upd_name_sni": "Puente Auto-Tracker (SNI)",
        "upd_ver_initial": "inicial",
        "upd_ver_unknown": "desconocida",
        # Safe updater validators
        "val_offline_missing_script": "No se encontró DungeonRandomizer.py en la nueva versión.",
        "val_offline_help_error": "Error ejecutando DungeonRandomizer.py --help: {error}",
        "val_offline_startup_failed": (
            "La nueva versión no arrancó correctamente (posible dependencia nueva o cambio incompatible): {detail}"
        ),
        "val_offline_missing_flags": (
            "Cambio incompatible detectado en los argumentos CLI de ALttPDoorRandomizer. "
            "Faltan flags usados por ALTTPR Deck: {flags}"
        ),
        "val_offline_ok": "Compatible: arranca correctamente y conserva todos los flags CLI.",
        "val_tracker_missing_file": "Falta archivo esperado en Community Tracker: {file}",
        "val_tracker_autot_broken": (
            "Cambio incompatible en js/autot.js: cambió la función de conexión WebSocket y el parche LAN ya no encaja."
        ),
        "val_tracker_url_broken": (
            "Cambio incompatible en js/index.js: el formato de flags de URL (?f=...) ha cambiado; "
            "habría que actualizar el generador de enlaces/QR."
        ),
        "val_tracker_html_broken": "Cambio inesperado en la estructura HTML de tracker.html.",
        "val_tracker_ok": "Compatible: conserva el gancho WebSocket LAN y el formato exacto de flags URL.",
        "val_schema_invalid": "La respuesta de alttpr.com/randomizer/settings no es un JSON válido.",
        "val_schema_missing": "alttpr.com eliminó o renombró categorías usadas por la app: {keys}",
        "val_schema_new_keys": "Compatible, pero alttpr.com añadió categorías nuevas que aún no están en la UI: {keys}",
        "val_schema_ok": "Esquema 100% compatible.",
        "val_sni_missing_bin": "No se encontró el binario ejecutable 'sni' en el paquete descargado.",
        "val_sni_crashed": "El nuevo binario de SNI se cerró inesperadamente (exit {code}).",
        "val_sni_ok": "Compatible: el binario SNI arranca y responde al protocolo USB2SNES WebSocket.",
        "val_sni_no_response": "El nuevo binario de SNI no respondió al protocolo USB2SNES en el puerto de prueba.",
        "val_sni_no_asset": "No se encontró un paquete compatible de SNI para este sistema operativo en la última release.",
        # Safe updater execution messages
        "upd_online_connect_err": "No se pudo conectar con alttpr.com: {error}",
        "upd_online_blocked": (
            "Actualización cancelada para no romper nada: {reason}. "
            "Comprueba si hay una versión nueva de ALTTPR Deck o abre un issue en GitHub."
        ),
        "upd_online_warn": (
            "Caché y {count} sprites actualizados, PERO alttpr.com añadió "
            "categorías nuevas ({keys}). Todo sigue funcionando; actualiza ALTTPR Deck cuando se añadan a la UI."
        ),
        "upd_online_ok": "Esquema oficial y {count} sprites actualizados correctamente.",
        "upd_conn_err": "Error de conexión: {error}",
        "upd_already_latest": "Ya estás en la última versión ({version}).",
        "upd_offline_blocked": (
            "NO actualizado para proteger tu instalación ({version}): {reason} "
            "Tu versión actual sigue intacta; comprueba si hay una actualización de ALTTPR Deck."
        ),
        "upd_offline_ok": "Actualizado a {version} ({commit_msg}). {reason}",
        "upd_offline_err": "Error actualizando motor offline: {error}",
        "upd_tracker_blocked": (
            "NO actualizado para proteger tu tracker ({version}): {reason} "
            "Tu versión actual sigue intacta; comprueba si hay una actualización de ALTTPR Deck."
        ),
        "upd_tracker_ok": "Actualizado a {version} ({commit_msg}). {reason}",
        "upd_tracker_err": "Error actualizando tracker: {error}",
        "upd_sni_blocked": (
            "NO actualizado ({version}): {reason} Tu SNI actual sigue funcionando sin cambios."
        ),
        "upd_sni_ok": "SNI actualizado a {version}. {reason}",
        "upd_sni_err": "Error actualizando SNI: {error}",
    },
}


def tr(lang: str | None, key: str, **kwargs: object) -> str:
    """Translate a backend message key into the requested language (defaults to English)."""
    code = normalize_lang(lang)
    template = MESSAGES.get(code, MESSAGES[DEFAULT_LANGUAGE]).get(
        key, MESSAGES[DEFAULT_LANGUAGE].get(key, key)
    )
    if kwargs:
        return template.format(**kwargs)
    return template
