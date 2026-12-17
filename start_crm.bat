@echo off
cd /d "%~dp0"

if not exist ".venv\Scripts\python.exe" (
    echo Setting up for first run...
    py -m venv .venv || python -m venv .venv
    ".venv\Scripts\python.exe" -m pip install -r requirements.txt
    ".venv\Scripts\python.exe" manage.py migrate
    echo.
    echo Create your admin account:
    ".venv\Scripts\python.exe" manage.py createsuperuser
)

".venv\Scripts\python.exe" run_server.py %*
pause
