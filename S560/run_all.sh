#!/usr/bin/env bash
set -euo pipefail
ROOT=$(cd "$(dirname "$0")" && pwd)

echo "Running Project A tests..."
cd "$ROOT/Project_A_FlickerUI"
if [ ! -d ".venv" ]; then
  bash setup.sh
fi
. .venv/bin/activate
bash run_tests.sh

echo "Running Project B tests..."
cd "$ROOT/Project_B_SmoothUI"
if [ ! -d ".venv" ]; then
  bash setup.sh
fi
. .venv/bin/activate
bash run_tests.sh

# Aggregate results
cd "$ROOT"
mkdir -p results
cp Project_A_FlickerUI/results/*.json results/ || true
cp Project_B_SmoothUI/results/*.json results/ || true

# ensure both projects used the canonical test data
cp test_data.json Project_A_FlickerUI/data/test_data.json || true
cp test_data.json Project_B_SmoothUI/data/test_data.json || true

# Run aggregator to create compare_report.md
python - <<'PY'
import json, glob, os
root = os.getcwd()
pre = [json.load(open(f)) for f in glob.glob('Project_A_FlickerUI/results/result_*.json')]
post = [json.load(open(f)) for f in glob.glob('Project_B_SmoothUI/results/result_*.json')]
# Combine by test id
out_pre = {e['test_id']: e['metrics'] for e in pre}
out_post = {e['test_id']: e['metrics'] for e in post}
compare = {}
for t in sorted(set(list(out_pre.keys()) + list(out_post.keys()))):
    compare[t] = {'pre': out_pre.get(t), 'post': out_post.get(t)}
with open('results/aggregated_results_pre.json', 'w') as fh: json.dump(out_pre, fh, indent=2)
with open('results/aggregated_results_post.json', 'w') as fh: json.dump(out_post, fh, indent=2)
with open('compare_report.md', 'w') as fh:
    fh.write('# Automated Comparison for Real-Time Collaboration UI\n\n')
    fh.write('This report aggregates results of baseline (Project A) and improved (Project B) tests.\n\n')
    fh.write('| Test ID | Metric | Pre | Post |\n|---------|--------|-----|------|\n')
    for t, m in compare.items():
        # find keys from pre or post
        keys = set()
        if m['pre']: keys |= set(m['pre'].keys())
        if m['post']: keys |= set(m['post'].keys())
        for k in sorted(keys):
            fh.write(f'| {t} | {k} | {m.get("pre",{}).get(k, "-") } | {m.get("post",{}).get(k, "-") } |\n')
    fh.write('\n\n---\n\nScreenshots are available under Project_A_FlickerUI/screenshots and Project_B_SmoothUI/screenshots.\n')
PY

echo "Annotating images..."
python annotate_images.py || true

echo "Done. Aggregated output in results/ and report compare_report.md"
