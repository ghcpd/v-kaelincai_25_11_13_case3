#!/bin/bash
set -e
ROOT=$(cd "$(dirname "$0")" && pwd)
cd "$ROOT"
if [ ! -d ".venv" ]; then
  python -m venv .venv
fi
source .venv/bin/activate
pip install -r requirements.txt
python -m playwright install
# start server
mkdir -p logs
uvicorn src.server:app --host 127.0.0.1 --port 8000 > logs/server.log 2>&1 &
SERVER_PID=$!
sleep 1
# run tests
pytest -q tests/test_pre_flicker.py tests/test_pre_overlap.py tests/test_pre_ui_props.py tests/test_pre_timing.py
python annotate_images.py
python evaluate_results.py

# shutdown
kill $SERVER_PID
