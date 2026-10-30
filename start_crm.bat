@echo off
cd /d "%~dp0"

where cloudflared >nul 2>&1
if errorlevel 1 (
    echo cloudflared not found, installing...
    powershell -Command "New-Item -ItemType Directory -Force -Path '%USERPROFILE%\.local\bin'; Invoke-WebRequest -Uri 'https://github.com/cloudflare/cloudflared/releases/latest/download/cloudflared-windows-amd64.exe' -OutFile '%USERPROFILE%\.local\bin\cloudflared.exe'"
    set "PATH=%USERPROFILE%\.local\bin;%PATH%"
)

if not exist ".venv\Scripts\python.exe" (
    echo Setting up for first run...
    py -m venv .venv || python -m venv .venv
    ".venv\Scripts\python.exe" -m pip install -r requirements.txt
    ".venv\Scripts\python.exe" manage.py migrate
    echo.
    echo Create your admin account:
    ".venv\Scripts\python.exe" manage.py createsuperuser
)

".venv\Scripts\python.exe" run_server.py --tunnel %*
pause
