#!/usr/bin/env bash
set -e
cd "$(dirname "$0")"

if ! command -v cloudflared &>/dev/null; then
    echo "cloudflared not found, installing..."
    mkdir -p "$HOME/.local/bin"
    curl -L "https://github.com/cloudflare/cloudflared/releases/latest/download/cloudflared-linux-amd64" \
        -o "$HOME/.local/bin/cloudflared"
    chmod +x "$HOME/.local/bin/cloudflared"
    export PATH="$HOME/.local/bin:$PATH"
fi

if [ ! -d ".venv" ]; then
    echo "Setting up for first run..."
    python3 -m venv .venv
    .venv/bin/pip install -r requirements.txt
    .venv/bin/python manage.py migrate
    echo ""
    echo "Create your admin account:"
    .venv/bin/python manage.py createsuperuser
fi

.venv/bin/python run_server.py --tunnel "$@"
