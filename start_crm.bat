@echo off
setlocal enabledelayedexpansion
cd /d "%~dp0"

set "PYRUNTIME=.pyruntime\win"
set "PYVER=3.13.17"
set "PYEXE="
set "USING_LOCAL_PY=0"

py -3 --version >nul 2>&1
if not errorlevel 1 set "PYEXE=py -3"

if not defined PYEXE (
    for /f "delims=" %%v in ('python --version 2^>^&1') do set "PYVEROUT=%%v"
    echo !PYVEROUT! | findstr /b /c:"Python 3" >nul
    if not errorlevel 1 set "PYEXE=python"
)

if not defined PYEXE (
    if not exist "%PYRUNTIME%\python.exe" (
        echo Python not found on this system. Downloading a local copy ^(no system install, no admin^)...
        if /i "%PROCESSOR_ARCHITECTURE%"=="ARM64" (
            set "PYZIP=python-%PYVER%-embed-arm64.zip"
        ) else (
            set "PYZIP=python-%PYVER%-embed-amd64.zip"
        )
        mkdir "%PYRUNTIME%" 2>nul
        powershell -NoProfile -Command "Invoke-WebRequest -Uri 'https://www.python.org/ftp/python/%PYVER%/!PYZIP!' -OutFile '%PYRUNTIME%\py.zip'"
        powershell -NoProfile -Command "Expand-Archive -Path '%PYRUNTIME%\py.zip' -DestinationPath '%PYRUNTIME%' -Force"
        del "%PYRUNTIME%\py.zip"
        for %%f in ("%PYRUNTIME%\python3*._pth") do (
            powershell -NoProfile -Command "(Get-Content '%%f') -replace '#import site','import site' | Set-Content '%%f'"
        )
        powershell -NoProfile -Command "Invoke-WebRequest -Uri 'https://bootstrap.pypa.io/get-pip.py' -OutFile '%PYRUNTIME%\get-pip.py'"
        "%PYRUNTIME%\python.exe" "%PYRUNTIME%\get-pip.py" --no-warn-script-location
    )
    set "PYEXE=%PYRUNTIME%\python.exe"
    set "USING_LOCAL_PY=1"
)

if "!USING_LOCAL_PY!"=="1" (
    if not exist "%PYRUNTIME%\Lib\site-packages\django" (
        echo Setting up for first run...
        !PYEXE! -m pip install -r requirements.txt
        !PYEXE! manage.py migrate
        echo.
        echo Create your admin account:
        !PYEXE! manage.py createsuperuser
    )
    !PYEXE! run_server.py %*
) else (
    if not exist ".venv\Scripts\python.exe" (
        echo Setting up for first run...
        !PYEXE! -m venv .venv
        ".venv\Scripts\python.exe" -m pip install -r requirements.txt
        ".venv\Scripts\python.exe" manage.py migrate
        echo.
        echo Create your admin account:
        ".venv\Scripts\python.exe" manage.py createsuperuser
    )
    ".venv\Scripts\python.exe" run_server.py %*
)
pause
