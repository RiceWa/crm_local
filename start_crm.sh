#!/usr/bin/env bash
set -e
cd "$(dirname "$0")"

if [ ! -d ".venv" ]; then
    echo "Setting up for first run..."
    python3 -m venv .venv
    .venv/bin/pip install -r requirements.txt
    .venv/bin/python manage.py migrate
    echo ""
    echo "Create your admin account:"
    .venv/bin/python manage.py createsuperuser
fi

.venv/bin/python run_server.py "$@"
