#!/usr/bin/env bash
set -euo pipefail
. .venv/bin/activate
uvicorn src.app:app --reload --host 127.0.0.1 --port 8002
