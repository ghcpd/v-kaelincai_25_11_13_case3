import json
from pathlib import Path

r = Path('results') / 'results_post.json'
if not r.exists():
    print('No results_post.json')
    exit(0)
res = json.load(open(r))
pass_all = True
for case in res:
    frames = case.get('frames_captured', 1)
    flick_rate = case.get('flicker_count', 0) / frames
    overlap = case.get('overlap_pct', 0)
    smooth = case.get('animation_score', 0)
    print(case['case_id'], 'flick_rate', flick_rate, 'overlap', overlap, 'animation', smooth)
    if flick_rate > 0.01:
        pass_all = False
        print('FAIL: flicker rate > 1%')
    if overlap > 0.05:
        pass_all = False
        print('FAIL: overlap > 5%')
print('PASS' if pass_all else 'FAIL')
open('results/eval_post.txt','w').write('PASS' if pass_all else 'FAIL')
