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
 if errorlevel 1 echo Optional duration extractor unavailable.
)
"%PY%" -c "from PIL import Image; print('Dependencies ready')"
if errorlevel 1 goto fail
"%PY%" SafeTube.py %*
if errorlevel 1 goto fail
exit /b 0
:fail
echo SafeTube could not start. Please send a screenshot of this window.
pause
exit /b 1
