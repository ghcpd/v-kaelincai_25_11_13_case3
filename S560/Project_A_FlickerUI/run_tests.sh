#!/usr/bin/env bash
set -euo pipefail
ROOT=$(cd "$(dirname "$0")/.." && pwd)
cd "$ROOT/Project_A_FlickerUI"

# Use system venv
if [ ! -d ".venv" ]; then
  echo "Creating venv and installing requirements..."
  bash setup.sh
fi

. .venv/bin/activate

# run tests (this will start servers as needed)
pytest -q

# collect result files
mkdir -p results
cp tests/results/*.json results/ || true
cp tests/*.log results/ || true

echo "Project A tests complete. Results in $(pwd)/results"
