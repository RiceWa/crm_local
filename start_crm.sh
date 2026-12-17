#!/usr/bin/env bash
set -e
cd "$(dirname "$0")"

PYRUNTIME=".pyruntime/linux"
PYEXE=""

if command -v python3 &>/dev/null; then
    PYEXE="python3"
fi

if [ -z "$PYEXE" ]; then
    if [ ! -x "$PYRUNTIME/bin/python3" ]; then
        echo "Python not found on this system. Downloading a local copy (no system install, no sudo)..."
        case "$(uname -m)" in
            x86_64) TARGET="x86_64-unknown-linux-gnu" ;;
            aarch64|arm64) TARGET="aarch64-unknown-linux-gnu" ;;
            *) echo "Unsupported architecture: $(uname -m)"; exit 1 ;;
        esac
        PYVER="3.13.18+20261215"
        URL="https://github.com/astral-sh/python-build-standalone/releases/download/20261215/cpython-${PYVER}-${TARGET}-install_only.tar.gz"
        mkdir -p "$PYRUNTIME"
        curl -L "$URL" -o "$PYRUNTIME/py.tar.gz"
        tar -xzf "$PYRUNTIME/py.tar.gz" -C "$PYRUNTIME" --strip-components=1
        rm "$PYRUNTIME/py.tar.gz"
    fi
    PYEXE="$PYRUNTIME/bin/python3"
fi

if [ ! -d ".venv" ]; then
    echo "Setting up for first run..."
    "$PYEXE" -m venv .venv
    .venv/bin/pip install -r requirements.txt
    .venv/bin/python manage.py migrate
    echo ""
    echo "Create your admin account:"
    .venv/bin/python manage.py createsuperuser
fi

.venv/bin/python run_server.py "$@"
