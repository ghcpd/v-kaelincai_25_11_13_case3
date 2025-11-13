#!/usr/bin/env bash
set -euo pipefail
PROJECTS=("Project_A_FlickerUI" "Project_B_SmoothUI")
for project in "${PROJECTS[@]}"; do
  (cd "$project" && ./setup.sh)
  (cd "$project" && ./run_tests.sh)
done
mkdir -p results
cp Project_A_FlickerUI/results/results_pre.json results/results_pre.json
cp Project_B_SmoothUI/results/results_post.json results/results_post.json
python scripts/generate_report.py
echo "All artifacts generated: see compare_report.md and results/"
