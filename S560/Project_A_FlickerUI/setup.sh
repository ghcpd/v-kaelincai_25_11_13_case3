#!/usr/bin/env bash
set -euo pipefail
python -m venv .venv
. .venv/bin/activate
pip install --upgrade pip
pip install -r requirements.txt
# install browsers for playwright
python -m playwright install

echo "Project A environment ready. Activate with: source .venv/bin/activate" 
