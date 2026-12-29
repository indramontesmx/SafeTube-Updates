@echo off
setlocal
cd /d "%~dp0"
if not exist ".venv\Scripts\python.exe" (
 py -3.12 -m venv .venv
 if errorlevel 1 py -3.13 -m venv .venv
 if errorlevel 1 py -3.11 -m venv .venv
 if errorlevel 1 goto fail
)
set "PY=.venv\Scripts\python.exe"
"%PY%" -c "from PIL import Image" >nul 2>&1
if errorlevel 1 (
 "%PY%" -m pip install --upgrade pip
 "%PY%" -m pip install --only-binary=:all: Pillow
 if errorlevel 1 goto fail
)
"%PY%" -c "import yt_dlp" >nul 2>&1
if errorlevel 1 (
 "%PY%" -m pip install yt-dlp
 if errorlevel 1 goto fail
)
"%PY%" -c "from PIL import Image; print('Dependencies ready')"
if errorlevel 1 goto fail
"%PY%" -m pip install pyinstaller
if errorlevel 1 goto fail
"%PY%" -m PyInstaller --noconfirm --clean --onedir --windowed --name SafeTube --collect-all yt_dlp --add-data "blacklist_art.png;." --add-data "logo.webp;." --add-data "bliss_logo.png;." --add-data "christmas_logo.png;." --add-data "intro_frames;intro_frames" --add-data "azure_frames;azure_frames" SafeTube.py
if errorlevel 1 goto fail
echo Build complete.
pause
exit /b 0
:fail
echo Build failed. Please send a screenshot of this window.
pause
exit /b 1
