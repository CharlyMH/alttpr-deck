#Requires -Version 5.1
$ErrorActionPreference = "Stop"

$AppDir = (Resolve-Path (Join-Path $PSScriptRoot "..")).Path
Set-Location $AppDir

Write-Host "==> [ALTTPR Deck] Setting up Windows environment in $AppDir" -ForegroundColor Cyan

# Ensure persistent data directories exist
foreach ($Sub in @("data\base_rom", "data\sprites_cache", "data\tmp")) {
    New-Item -ItemType Directory -Force -Path (Join-Path $AppDir $Sub) | Out-Null
}

# Locate Python 3
$PyCmd = $null
if (Get-Command py -ErrorAction SilentlyContinue) {
    $PyCmd = @("py", "-3")
} elseif (Get-Command python -ErrorAction SilentlyContinue) {
    $PyCmd = @("python")
} elseif (Get-Command python3 -ErrorAction SilentlyContinue) {
    $PyCmd = @("python3")
} else {
    throw "Python 3.11+ was not found in PATH. Install Python 3 from https://www.python.org/downloads/ and check 'Add Python to PATH'."
}

function Invoke-SystemPython {
    param([string[]]$PyArgs)
    if ($PyCmd.Length -gt 1) {
        & $PyCmd[0] $PyCmd[1] @PyArgs
    } else {
        & $PyCmd[0] @PyArgs
    }
    if ($LASTEXITCODE -ne 0) {
        throw "Python command failed with exit code $LASTEXITCODE"
    }
}

# Download SNI (Windows), Dunka Community Tracker, ALttPDoorRandomizer,
# bsnes_mercury_balanced_libretro.dll, and prebuilt Windows Electron x64.
if ($env:ALTTPR_SKIP_BOOTSTRAP -ne "1") {
    Write-Host "==> Checking third-party runtime components..."
    Invoke-SystemPython @((Join-Path $AppDir "scripts\bootstrap-vendor.py"))
}

# Create or rebuild virtual environment if missing or broken
$VenvPython = Join-Path $AppDir ".venv\Scripts\python.exe"
$NeedVenv = $true
if (Test-Path $VenvPython) {
    & $VenvPython -m pip --version 2>$null | Out-Null
    if ($LASTEXITCODE -eq 0) {
        $NeedVenv = $false
    }
}

if ($NeedVenv) {
    Write-Host "==> Creating/rebuilding Python virtual environment..."
    if (Test-Path (Join-Path $AppDir ".venv")) {
        Remove-Item -Recurse -Force (Join-Path $AppDir ".venv")
    }
    Invoke-SystemPython @("-m", "venv", (Join-Path $AppDir ".venv"))
}

Write-Host "==> Installing/updating Python dependencies..."
& $VenvPython -m pip install --upgrade pip | Out-Null
& $VenvPython -m pip install -r (Join-Path $AppDir "requirements.txt")
if ($LASTEXITCODE -ne 0) {
    throw "Failed to install Python requirements."
}

# Copy bsnes_mercury_balanced_libretro.dll into detected RetroArch cores folder if present
$CoreSrc = Join-Path $AppDir "vendor\cores\bsnes_mercury_balanced_libretro.dll"
if (Test-Path $CoreSrc) {
    $CoreTargets = @(
        "C:\RetroArch-Win64\cores",
        (Join-Path $env:APPDATA "RetroArch\cores"),
        (Join-Path ${env:ProgramFiles(x86)} "Steam\steamapps\common\RetroArch\cores")
    )
    foreach ($Dir in $CoreTargets) {
        if ($Dir -and (Test-Path $Dir)) {
            Copy-Item -Force $CoreSrc $Dir
            Write-Host "==> Installed bsnes_mercury_balanced_libretro.dll into $Dir (SNI-compatible)"
        }
    }
}

# Install Steam Big Picture artwork if ALTTPR Deck has already been added as a Non-Steam Game
try {
    & $VenvPython (Join-Path $AppDir "scripts\install-steam-artwork.py")
} catch {
    # Optional step
}

Write-Host ""
Write-Host "All set! Next steps on Windows:" -ForegroundColor Green
Write-Host "  1. Copy your vanilla JP 1.0 base ROM (.sfc) into: $AppDir\data\base_rom\"
Write-Host "  2. Launch ALTTPR Deck by running: $AppDir\scripts\launch-alttpr-deck.bat"
Write-Host "  3. (Optional) Add scripts\launch-alttpr-deck.bat to Steam as a Non-Steam Game and re-run setup-windows.ps1 to apply Steam Big Picture artwork."
