#!/usr/bin/env bash
set -euo pipefail
ROOT=$(cd "$(dirname "$0")/.." && pwd)
cd "$ROOT/Project_B_SmoothUI"

if [ ! -d ".venv" ]; then
  bash setup.sh
fi
. .venv/bin/activate

pytest -q

mkdir -p results
cp results/*.json results/ || true

echo "Project B tests complete. Results in $(pwd)/results"
