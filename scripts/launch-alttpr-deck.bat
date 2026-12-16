@echo off
setlocal

set "APP_DIR=%~dp0.."
for %%I in ("%APP_DIR%") do set "APP_DIR=%%~fI"

if "%ALTTPR_DECK_DATA_DIR%"=="" set "ALTTPR_DECK_DATA_DIR=%APP_DIR%\data"
if "%ALTTPR_DECK_PORT%"=="" set "ALTTPR_DECK_PORT=8765"

if not exist "%ALTTPR_DECK_DATA_DIR%" mkdir "%ALTTPR_DECK_DATA_DIR%"

cd /d "%APP_DIR%"

set "ELECTRON_BIN=%APP_DIR%\electron\node_modules\electron\dist\electron.exe"
if exist "%ELECTRON_BIN%" (
    "%ELECTRON_BIN%" "%APP_DIR%\electron" %*
    exit /b %ERRORLEVEL%
)

echo Electron binary not found at "%ELECTRON_BIN%". Starting backend and opening browser...
start "" /B "%APP_DIR%\.venv\Scripts\python.exe" "%APP_DIR%\run_server.py"
timeout /t 2 /nobreak >nul
start "" "http://127.0.0.1:%ALTTPR_DECK_PORT%/"
endlocal
