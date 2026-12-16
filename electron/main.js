"use strict";

const { app, BrowserWindow } = require("electron");
const { spawn } = require("child_process");
const http = require("http");
const path = require("path");

const PROJECT_ROOT = path.resolve(__dirname, "..");
const PORT = parseInt(process.env.ALTTPR_DECK_PORT || "8765", 10);
const URL = `http://127.0.0.1:${PORT}/`;
const IS_WIN = process.platform === "win32";
const IN_GAMESCOPE = Boolean(
  process.env.GAMESCOPE_WAYLAND_DISPLAY ||
  process.env.SteamDeck === "1" ||
  process.env.SteamTenfoot === "1" ||
  process.env.ALTTPR_DECK_FULLSCREEN === "1"
);

let backendProc = null;

function checkBackendUp() {
  return new Promise((resolve) => {
    const req = http.get(`http://127.0.0.1:${PORT}/api/settings`, (res) => {
      res.resume();
      resolve(res.statusCode === 200);
    });
    req.on("error", () => resolve(false));
    req.setTimeout(800, () => {
      req.destroy();
      resolve(false);
    });
  });
}

async function ensureBackendRunning() {
  if (await checkBackendUp()) return;

  const venvPython = IS_WIN
    ? path.join(PROJECT_ROOT, ".venv", "Scripts", "python.exe")
    : path.join(PROJECT_ROOT, ".venv", "bin", "python3");
  const serverScript = path.join(PROJECT_ROOT, "run_server.py");

  backendProc = spawn(venvPython, [serverScript], {
    cwd: PROJECT_ROOT,
    env: { ...process.env, ALTTPR_DECK_PORT: String(PORT) },
    stdio: "inherit",
    windowsHide: true,
  });

  for (let i = 0; i < 60; i++) {
    if (await checkBackendUp()) return;
    await new Promise((r) => setTimeout(r, 250));
  }
  throw new Error(`ALTTPR Deck backend did not respond at ${URL}`);
}

function createWindow() {
  const win = new BrowserWindow({
    width: 1280,
    height: 800,
    fullscreen: IN_GAMESCOPE,
    backgroundColor: "#0c1218",
    autoHideMenuBar: true,
    icon: path.join(PROJECT_ROOT, "assets", "steam", "icon.png"),
    title: "ALTTPR Deck",
    webPreferences: {
      contextIsolation: true,
      nodeIntegration: false,
    },
  });

  win.loadURL(URL);
}

app.whenReady().then(async () => {
  try {
    await ensureBackendRunning();
    createWindow();
  } catch (err) {
    console.error(err);
    app.quit();
  }
});

app.on("window-all-closed", () => {
  if (backendProc && !process.env.ALTTPR_DECK_KEEP_BACKEND) {
    backendProc.kill("SIGTERM");
  }
  app.quit();
});
