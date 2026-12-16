# ALTTPR Deck

<p align="center">
  <img src="assets/steam/capsule_wide.png" alt="ALTTPR Deck" width="680" />
</p>

A controller-first **A Link to the Past Randomizer (ALTTPR)** seed generator, launcher, and Wi-Fi LAN Auto-Tracker hub built specifically for **Steam Deck (Gaming Mode)**.

Generate seeds online via [alttpr.com](https://alttpr.com/) or **100% offline** with Door Shuffle, customize sprites & cosmetics with favorites/randomization, launch **RetroArch** directly with auto-tracking enabled, and scan a QR code on your phone or open a short link on your PC for instant live auto-tracking over local Wi-Fi.

> **Built with Google Antigravity:** This project — including its backend, gamepad-first frontend, SteamOS setup scripts, test suite, and Steam Gaming Mode artwork — was designed and generated using **Google Antigravity**.

---

## Features

- **1280×800 Gamepad-First UI**: Full Steam Deck controller navigation (`D-Pad`, `L1`/`R1` tabs, `L2`/`R2` instant option cycling, `A` edit/confirm, `X` quick generate & play, `Y` Tracker QR, `View` contextual help `?` or favorite toggle `★`, right stick scroll).
- **Bilingual UI (English & Spanish)**: Defaults to **English** and remembers your chosen language in **Settings → Language / Idioma** (including contextual help modals, community presets, updater messages, and the mobile tracker keep-awake button).
- **Full `alttpr.com` v31+ Support**:
  - Popular community presets + save your own custom presets.
  - Today's **Daily Challenge** & **Import by Hash / URL**.
  - **Native ALTTPR Customizer** (dungeon/prize rules, ROM timer & clocks, 15 individual custom glitches, starting equipment, and item pool overrides) + raw `customizer-settings.json` import.
  - **Batch seed generation** (1–20 seeds at once) with live progress.
  - **500+ Link Sprites & Cosmetics** with starred favorites (`★`) and per-seed randomization (`Fixed` / `Favorites` / `All`).
- **100% Offline Engine**: Automatic fallback (or forced offline mode) powered by `ALttPDoorRandomizer`, including **Door Shuffle** (`Vanilla`, `Basic`, `Partitioned`, `Crossed`).
- **Wi-Fi LAN Auto-Tracker (Zero HTTPS / Firewall Hassle)**:
  - Bundled headless **SNI** bridge + same-origin WebSocket proxy (`/ws/sni`) + self-hosted **ALTTPR Community Tracker (Dunka)**.
  - Scannable **QR codes** and short bookmarkable URLs: `/m` (Mobile vertical), `/c` (Tablet compact), `/pc` (Desktop full map), `/config` (Configurator).
  - Automatic active Link sprite sync + 1-tap **Keep Screen On** widget for phones.
  - Direct SNI WebSocket (`ws://<DECK_IP>:23074`) for **PopTracker** or **EmoTracker** on PC.
- **Safe Staged Updater**: Checks and downloads updates for `alttpr.com` schema/sprites, `ALttPDoorRandomizer`, Dunka Community Tracker, and SNI into staging, validates compatibility gates (CLI flags, WebSocket/URL hooks, live USB2SNES smoke test), and blocks breaking changes before touching your working setup.
- **SteamOS-Safe Persistence & Artwork**: Everything installs inside `~/alttpr-deck` (survives SteamOS updates without disabling read-only root) and includes an automatic Steam Gaming Mode artwork installer (vertical capsule, wide capsule, hero banner, transparent logo, and icon).

---

## Requirements

- **Steam Deck** (SteamOS), **x86_64 Linux**, or **Windows 10/11 x64** *(Beta — see note below)*.
- **Python 3.11+** (preinstalled on SteamOS / most Linux distros; on Windows install from [python.org](https://www.python.org/downloads/) with *"Add Python to PATH"*).
- **RetroArch** installed via Flatpak (e.g., **EmuDeck** or Discover: `org.libretro.RetroArch`), native Linux package, or Windows installer / Steam (`C:\RetroArch-Win64` or Steam RetroArch).
- Your own legally obtained vanilla ***The Legend of Zelda: A Link to the Past* (Japan v1.0)** SNES ROM (`.sfc` or `.smc`, unheadered MD5 `03a63945398191337e896e5771f77173`).
  - *No copyrighted ROMs or game files are included in this repository.*

---

## Installation on Steam Deck

Everything runs inside your home directory (`~/alttpr-deck`) — **no `sudo`, no `pacman`, and no Node.js installation required on SteamOS**.

### Option A: Install directly on your Steam Deck (Recommended)

1. Switch your Steam Deck to **Desktop Mode** and open **Konsole**.
2. Clone the repository and run the setup script:
   ```bash
   git clone https://github.com/CharlyMH/alttpr-deck.git ~/alttpr-deck
   cd ~/alttpr-deck
   ./scripts/setup-steamdeck.sh
   ```
   `setup-steamdeck.sh` automatically:
   - Downloads all third-party runtime components (`SNI`, `ALTTPR Community Tracker`, `ALttPDoorRandomizer`, `bsnes_mercury_balanced` Libretro core, and prebuilt Linux x64 `Electron`) via `scripts/bootstrap-vendor.py`.
   - Creates a local Python `.venv` and installs Python requirements.
   - Installs `bsnes_mercury_balanced_libretro.so` into Flatpak RetroArch's cores folder (recommended by SNI for full `SET_MEMORY_MAPS` auto-tracking).
   - Creates the desktop launcher (`~/.local/share/applications/alttpr-deck.desktop`).
3. Copy your vanilla **JP 1.0** base ROM into:
   ```text
   ~/alttpr-deck/data/base_rom/
   ```
   *(ALTTPR Deck also auto-detects valid JP 1.0 ROMs in `~/Emulation/roms/snes/`.)*
4. Add **ALTTPR Deck** to Steam:
   - Open Steam (Desktop Mode) → **Games → Add a Non-Steam Game to My Library...** → select **ALTTPR Deck**.
   - Re-run `./scripts/setup-steamdeck.sh` once so `scripts/install-steam-artwork.py` automatically detects the new Steam shortcut AppID and installs all 5 Steam Gaming Mode artwork assets (`p.png`, `.png`, `_hero.png`, `_logo.png`, `_icon.png`).
5. Return to **Gaming Mode** and launch **ALTTPR Deck**!

### Option B: Deploy from another Linux PC over SSH

If you develop or customize ALTTPR Deck on another Linux machine:

1. Enable SSH on your Steam Deck (`sudo systemctl start sshd` in Desktop Mode Konsole).
2. Run from this repo on your PC:
   ```bash
   ./scripts/deploy.sh deck@<STEAM_DECK_IP>
   ```

---

## Installation on Windows (Beta)

> **Beta notice:** Windows support (for Windows PCs and Windows handhelds like ROG Ally / Legion Go with Steam Big Picture) is currently in **Beta** — cross-platform paths, launchers, and Windows binary resolvers are verified by automated unit tests, but have **not yet been tested on real Windows hardware**. Bug reports and PRs are very welcome!

1. Install **Python 3.11+** (checking *"Add Python to PATH"*) and **RetroArch** (Windows installer at `C:\RetroArch-Win64` or RetroArch on Steam).
2. Clone the repository and run the Windows setup script in PowerShell:
   ```powershell
   git clone https://github.com/CharlyMH/alttpr-deck.git
   cd alttpr-deck
   powershell -ExecutionPolicy Bypass -File .\scripts\setup-windows.ps1
   ```
   This downloads Windows `SNI` (`sni.exe`), `ALTTPR Community Tracker`, `ALttPDoorRandomizer`, `bsnes_mercury_balanced_libretro.dll`, and prebuilt Windows `Electron` x64 (no Node.js required), creates `.venv`, and copies the SNES core into RetroArch if detected.
3. Copy your vanilla **JP 1.0** base ROM into `data\base_rom\`.
4. Launch ALTTPR Deck via `scripts\launch-alttpr-deck.bat` (or add `scripts\launch-alttpr-deck.bat` to Steam as a Non-Steam Game and re-run `setup-windows.ps1` to auto-install Steam Big Picture artwork).

---

## Controller & Keyboard Controls

| Steam Deck Button | Keyboard | Action |
| :--- | :--- | :--- |
| **D-Pad / Left Stick** | Arrow Keys | Navigate zones, columns, and grids |
| **L1 / R1** | `Q` / `E` | Switch top-level tabs |
| **L2 / R2** | `[` / `]` or `PgUp` / `PgDn` | Quick-cycle focused option value |
| **A** | `Enter` / `Space` | Activate button, or enter/confirm Option Edit Mode |
| **B** | `Esc` | Close modal / exit Option Edit Mode |
| **X** | — | Generate & Play immediately |
| **Y** | — | Jump directly to Tracker QR tab |
| **View (Select)** | `H` or `?` | Show contextual option help, or toggle ★ Favorite on a sprite |
| **Right Stick** | Mouse Wheel | Scroll long panels and modals |

---

## Using the Wi-Fi Auto-Tracker

1. Connect your phone, tablet, or PC to the **same Wi-Fi network** as your Steam Deck.
2. Launch a seed from **Play** or **History** (ALTTPR Deck launches RetroArch with `--appendconfig` enabling UDP network commands on port `55355` automatically).
3. Press **Y** (or open the **Tracker QR** tab) and scan the QR code, or bookmark one of the short URLs on your LAN:
   - `http://<DECK_IP>:8765/m` — Mobile (Vertical map)
   - `http://<DECK_IP>:8765/c` — Tablet (Compact map)
   - `http://<DECK_IP>:8765/pc` — PC (Full map)
   - `http://<DECK_IP>:8765/config` — Dunka Tracker Configurator
4. Using **PopTracker** or **EmoTracker** on PC? Point its USB2SNES/SNI connection to `ws://<DECK_IP>:23074`.

---

## Project Structure

```text
alttpr-deck/
├── assets/steam/           # Steam Gaming Mode artwork (vertical, wide, hero, logo, icon)
├── backend/                # FastAPI server, online/offline generators, ROM patcher, SNI, RetroArch, tracker proxy, safe updater, i18n
├── electron/               # Lightweight fullscreen Electron shell for Gaming Mode
├── frontend/               # 1280×800 gamepad-first UI (HTML, CSS, JS, EN/ES i18n)
├── scripts/                # Steam Deck setup, vendor bootstrapper, SSH deploy, launcher, Steam artwork installer
├── tests/                  # Pytest unit & integration suite
├── requirements.txt        # Python dependencies
└── run_server.py           # Local FastAPI/Uvicorn entry point
```

---

## Development & Testing

```bash
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt
.venv/bin/python3 -m pytest -v
```

To run the local web server directly (accessible at `http://127.0.0.1:8765`):

```bash
.venv/bin/python3 run_server.py
```

---

## Credits & Third-Party Projects

ALTTPR Deck stands on the shoulders of the amazing *A Link to the Past Randomizer* and open-source emulation communities. None of the upstream tools below are claimed as original work or redistributed in this repository — they are fetched directly from their official sources at setup time and credited here with their respective licenses:

| Project / Library | Authors / Source | License | Role in ALTTPR Deck |
| :--- | :--- | :--- | :--- |
| **[ALTTPR (`alttpr.com`)](https://alttpr.com/)** | Veetorp, Karkat, ChristosOwen, Smallhacker, Dessyreqt & the ALTTPR Community | MIT | Online seed generation API, official option definitions (`alttpr.com/en/options`), and community Link sprite catalog |
| **[ALttPDoorRandomizer](https://github.com/aerinon/ALttPDoorRandomizer)** | LLCoolDave (original), aerinon & contributors | MIT | 100% offline seed generation engine and Door Shuffle *(downloaded at setup; also checks `aioconsole` [GPL-3.0] as an external subprocess dependency)* |
| **[ALTTPR Community Tracker](https://github.com/bigdunka/alttptracker)** | Crossproduct, halfarebel, bigdunka, Catobat & contributors | All Rights Reserved *(no LICENSE file in upstream repo)* | Web-based item & map auto-tracker *(not redistributed in this repo — downloaded directly from upstream onto the user's device for local LAN use)* |
| **[SNI (Super Nintendo Interface)](https://github.com/alttpo/sni)** | alttpo & contributors | MIT | Headless USB2SNES / RetroArch memory bridge for live auto-tracking |
| **[pyz3r](https://github.com/tcprescott/pyz3r)** | tcprescott | Apache-2.0 | Python `alttpr.com` API client, Customizer payload conversion, and ROM cosmetic patching |
| **[python-bps-continued](https://pypi.org/project/python-bps-continued/)** | Python BPS contributors | WTFPL | Binary BPS ROM patch application |
| **[RetroArch & Libretro (`bsnes_mercury_balanced`)](https://www.libretro.com/)** | Libretro Team / near (byuu) | GPL-3.0 | SNES emulation and UDP `READ_CORE_MEMORY` / `SET_MEMORY_MAPS` support *(downloaded directly from Libretro Buildbot at setup)* |
| **[EmuDeck](https://www.emudeck.com/)** | EmuDeck Team | GPL-3.0 | Standard Steam Deck Flatpak RetroArch & ROM directory layout compatibility |
| **[FastAPI](https://fastapi.tiangolo.com/), [Uvicorn](https://www.uvicorn.org/), [httpx](https://www.python-httpx.org/), [websockets](https://websockets.readthedocs.io/), [Pydantic](https://docs.pydantic.dev/)** | Sebastián Ramírez, Encode & contributors | MIT / BSD-3-Clause | Local HTTP API and `/ws/sni` WebSocket proxy |
| **[Electron](https://www.electronjs.org/)** | OpenJS Foundation / Electron Contributors | MIT | Native fullscreen desktop container for Steam Gaming Mode |
| **[python-qrcode](https://github.com/lincolnloop/python-qrcode)** | Lincoln Loop & contributors | BSD-3-Clause | Pure-Python inline SVG QR code generation |
| **[Google Antigravity](https://antigravity.google/)** | Google | — | AI-assisted development platform used to design, build, test, and generate the project and artwork |

*The Legend of Zelda: A Link to the Past* is a trademark of Nintendo Co., Ltd. This is an unofficial, fan-made, non-commercial open-source utility and is not affiliated with or endorsed by Nintendo or Valve.

---

## License

- **Source code**: All original source code in this repository is released under the [MIT License](LICENSE).
- **Steam artwork (`assets/steam/` & `frontend/icon.png`)**: Included as **non-commercial fan art** inspired by *The Legend of Zelda: A Link to the Past* (1991) for personal Steam library use only; these graphics are **not** licensed for commercial redistribution under MIT, and all related characters, emblems, and trademarks (including the Triforce and Master Sword) remain the property of Nintendo Co., Ltd.
- **Third-party runtime components**: Components downloaded at setup by `scripts/bootstrap-vendor.py` and Python packages installed via `requirements.txt` remain governed by their respective upstream licenses (note that `aioconsole` [GPL-3.0] is listed in `requirements.txt` solely for the external `ALttPDoorRandomizer` subprocess and is not imported by ALTTPR Deck's own code).
