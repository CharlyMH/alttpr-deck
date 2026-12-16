#!/usr/bin/env bash
set -euo pipefail

APP_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
export ALTTPR_DECK_DATA_DIR="${ALTTPR_DECK_DATA_DIR:-$APP_DIR/data}"
export ALTTPR_DECK_PORT="${ALTTPR_DECK_PORT:-8765}"

mkdir -p "$ALTTPR_DECK_DATA_DIR"
LOG_FILE="$ALTTPR_DECK_DATA_DIR/launch.log"
exec > >(tee -a "$LOG_FILE") 2>&1

echo "=== [$(date -Iseconds)] Starting ALTTPR Deck ==="
echo "DISPLAY=${DISPLAY:-} WAYLAND_DISPLAY=${WAYLAND_DISPLAY:-} GAMESCOPE=${GAMESCOPE_WAYLAND_DISPLAY:-} SteamDeck=${SteamDeck:-}"

# Steam Gaming Mode injects Steam Linux Runtime LD_LIBRARY_PATH / LD_PRELOAD,
# which conflicts with Electron and system Python on SteamOS.
unset LD_LIBRARY_PATH LD_PRELOAD

cd "$APP_DIR"

# Use the native ELF Electron binary directly (does NOT require system node on SteamOS)
ELECTRON_NATIVE="$APP_DIR/electron/node_modules/electron/dist/electron"
if [[ -x "$ELECTRON_NATIVE" ]]; then
  ELECTRON_FLAGS=(--no-sandbox --disable-dev-shm-usage)
  if [[ -n "${DISPLAY:-}" ]]; then
    ELECTRON_FLAGS+=(--ozone-platform=x11)
  fi
  exec "$ELECTRON_NATIVE" "$APP_DIR/electron" "${ELECTRON_FLAGS[@]}" "$@"
fi

# Fallback: launch backend + open local browser if Electron is missing
echo "Electron native binary not found at $ELECTRON_NATIVE; falling back to backend + browser"
"$APP_DIR/.venv/bin/python3" "$APP_DIR/run_server.py" &
SERVER_PID=$!
trap 'kill "$SERVER_PID" 2>/dev/null || true' EXIT

for _ in $(seq 1 40); do
  if curl -fsS "http://127.0.0.1:${ALTTPR_DECK_PORT}/api/settings" >/dev/null 2>&1; then
    break
  fi
  sleep 0.25
done

if command -v xdg-open >/dev/null 2>&1; then
  xdg-open "http://127.0.0.1:${ALTTPR_DECK_PORT}/" >/dev/null 2>&1 || true
fi
wait "$SERVER_PID"
