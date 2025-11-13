#!/usr/bin/env bash
set -euo pipefail
if [ -d ".venv" ]; then
  source .venv/bin/activate
else
  echo "Virtualenv not found; please run ./setup.sh first."
  exit 1
fi
rm -f screenshots/screenshot_pre_* logs/log_pre.txt results/results_pre.json
pytest tests/tests_pre -q
echo "Project A tests finished; see results/results_pre.json, logs/log_pre.txt, screenshots/"
