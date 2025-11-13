#!/bin/bash
set -e
ROOT=$(cd "$(dirname "$0")" && pwd)
cd "$ROOT"
# Run Project A
pushd Project_A_FlickerUI
./run_tests.sh || true
popd
# Run Project B
pushd Project_B_SmoothUI
./run_tests.sh || true
popd
# copy results
mkdir -p shared_artifacts/results
cp Project_A_FlickerUI/results/*.json shared_artifacts/results/ || true
cp Project_B_SmoothUI/results/*.json shared_artifacts/results/ || true
# run aggregator
python compare_results.py
