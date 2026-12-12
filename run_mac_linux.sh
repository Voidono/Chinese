#!/usr/bin/env bash
set -eu
cd "$(dirname "$0")"
if [ ! -f .venv/bin/python ]; then python3 -m venv .venv; fi
.venv/bin/python -m pip install -r requirements.txt
if [ ! -f .env ]; then cp .env.example .env; fi
echo 'My Chinese Tutor: http://127.0.0.1:8000'
exec .venv/bin/python -m uvicorn app.main:app --host 127.0.0.1 --port 8000
