#!/usr/bin/env bash
set -euo pipefail

# Executed on the Steam Deck (or any Linux machine) inside the ALTTPR Deck directory.
APP_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$APP_DIR"

echo "==> [ALTTPR Deck] Setting up persistent environment in $APP_DIR"

mkdir -p "$APP_DIR/data/base_rom" "$APP_DIR/data/sprites_cache" "$APP_DIR/data/tmp"
mkdir -p "$HOME/.local/share/applications"

# Download SNI, Dunka Community Tracker, ALttPDoorRandomizer, bsnes_mercury core,
# and prebuilt Electron if not already present (e.g., on a fresh git clone).
if [[ "${ALTTPR_SKIP_BOOTSTRAP:-0}" != "1" ]]; then
  echo "==> Checking third-party runtime components..."
  python3 "$APP_DIR/scripts/bootstrap-vendor.py"
fi

# Create or repair Python virtualenv (SteamOS updates can bump the system Python
# minor version, breaking an existing .venv's site-packages path).
if [[ ! -x "$APP_DIR/.venv/bin/python3" ]] || ! "$APP_DIR/.venv/bin/python3" -m pip --version >/dev/null 2>&1; then
  echo "==> Creating/rebuilding Python virtual environment..."
  rm -rf "$APP_DIR/.venv"
  if ! python3 -m venv "$APP_DIR/.venv"; then
    python3 -m venv --without-pip "$APP_DIR/.venv"
  fi
  if ! "$APP_DIR/.venv/bin/python3" -m pip --version >/dev/null 2>&1; then
    "$APP_DIR/.venv/bin/python3" -m ensurepip --upgrade >/dev/null 2>&1 || \
      curl -fsSL https://bootstrap.pypa.io/get-pip.py | "$APP_DIR/.venv/bin/python3"
  fi
fi

echo "==> Installing/updating Python dependencies..."
"$APP_DIR/.venv/bin/python3" -m pip install --upgrade pip >/dev/null
"$APP_DIR/.venv/bin/python3" -m pip install -r "$APP_DIR/requirements.txt"

chmod +x "$APP_DIR/scripts/launch-alttpr-deck.sh" \
         "$APP_DIR/scripts/bootstrap-vendor.py" \
         "$APP_DIR/scripts/install-steam-artwork.py" \
         "$APP_DIR/run_server.py"

if [[ -f "$APP_DIR/electron/node_modules/electron/dist/electron" ]]; then
  chmod +x "$APP_DIR/electron/node_modules/electron/dist/electron"
fi
find "$APP_DIR/vendor/sni" -type f -name "sni" -exec chmod +x {} + 2>/dev/null || true

# Install bsnes_mercury_balanced core into Flatpak RetroArch (required by SNI for SET_MEMORY_MAPS)
RA_CORES_DIR="$HOME/.var/app/org.libretro.RetroArch/config/retroarch/cores"
if [[ -d "$RA_CORES_DIR" && -f "$APP_DIR/vendor/cores/bsnes_mercury_balanced_libretro.so" ]]; then
  cp -f "$APP_DIR/vendor/cores/bsnes_mercury_balanced_libretro.so" "$RA_CORES_DIR/"
  echo "==> Installed bsnes_mercury_balanced_libretro.so into $RA_CORES_DIR (SNI-compatible)"
fi

# Install desktop icon and Steam Gaming Mode grid/hero/logo artwork
if [[ -f "$APP_DIR/assets/steam/icon.png" ]]; then
  mkdir -p "$HOME/.local/share/icons/hicolor/512x512/apps"
  cp -f "$APP_DIR/assets/steam/icon.png" "$HOME/.local/share/icons/hicolor/512x512/apps/alttpr-deck.png"
fi

DESKTOP_FILE="$HOME/.local/share/applications/alttpr-deck.desktop"
cat > "$DESKTOP_FILE" <<EOF
[Desktop Entry]
Type=Application
Name=ALTTPR Deck
Comment=A Link to the Past Randomizer Generator & Wi-Fi Auto-Tracker for Steam Deck
Exec=$APP_DIR/scripts/launch-alttpr-deck.sh
Icon=$APP_DIR/assets/steam/icon.png
Path=$APP_DIR
Terminal=false
Categories=Game;Utility;
EOF

echo "==> Desktop entry created at: $DESKTOP_FILE"
"$APP_DIR/.venv/bin/python3" "$APP_DIR/scripts/install-steam-artwork.py" || true
echo ""
echo "All set! Next steps on your Steam Deck:"
echo "  1. Copy your vanilla JP 1.0 base ROM (.sfc) into: $APP_DIR/data/base_rom/"
echo "  2. In Desktop Mode, open Steam -> 'Add a Non-Steam Game' -> select 'ALTTPR Deck'."
echo "  3. Re-run './scripts/setup-steamdeck.sh' once to auto-install Steam Gaming Mode artwork."
echo "  4. Switch back to Gaming Mode and launch ALTTPR Deck with your controller."
