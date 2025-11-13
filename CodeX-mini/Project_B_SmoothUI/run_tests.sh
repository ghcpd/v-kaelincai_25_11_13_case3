#!/usr/bin/env bash
set -euo pipefail
if [ -d ".venv" ]; then
  source .venv/bin/activate
else
  echo "Virtualenv not found; please run ./setup.sh first."
  exit 1
fi
rm -f screenshots/screenshot_post_* logs/log_post.txt results/results_post.json
pytest tests/tests_post -q
echo "Project B tests finished; see results/results_post.json, logs/log_post.txt, screenshots/"
