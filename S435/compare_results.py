import json
from pathlib import Path
root = Path(__file__).resolve().parent
results = root / 'shared_artifacts' / 'results'
# aggregate available
pre_files = list((Path('Project_A_FlickerUI') / 'results').glob('results_pre*.json'))
post_files = list((Path('Project_B_SmoothUI') / 'results').glob('results_post*.json'))
pre = []
post = []
for f in pre_files:
    pre.extend(json.load(open(f)))
for f in post_files:
    post.extend(json.load(open(f)))
# write aggregated
results.mkdir(parents=True, exist_ok=True)
with open(results / 'results_pre.json', 'w') as f:
    json.dump(pre, f, indent=2)
with open(results / 'results_post.json', 'w') as f:
    json.dump(post, f, indent=2)
# copy screenshots and logs
import shutil
for p in ['Project_A_FlickerUI', 'Project_B_SmoothUI']:
    src = Path(p) / 'results'
    tgt = results / p
    if src.exists():
        tgt.mkdir(parents=True, exist_ok=True)
        for file in src.iterdir():
            shutil.copy(file, tgt / file.name)
    # copy server logs
    src_log = Path(p) / 'logs'
    if src_log.exists():
        for file in src_log.iterdir():
            shutil.copy(file, results / file.name)

# simple table metrics
metrics = []
for p in pre:
    case_id = p['case_id']
    post_entry = next((x for x in post if x['case_id']==case_id), None)
    metrics.append({
        'case': case_id,
        'flicker_pre': p.get('flicker_count', 0),
        'flicker_post': post_entry.get('flicker_count', 0) if post_entry else None,
        'overlap_pre': p.get('overlap_pct', 0),
        'overlap_post': post_entry.get('overlap_pct', 0) if post_entry else None,
        'animation_pre': p.get('animation_score', 0),
        'animation_post': post_entry.get('animation_score', 0) if post_entry else None
    })
with open(root / 'compare_report.md', 'w') as f:
    f.write('# Comparison Report\n\n')
    f.write('## Artifacts copied to shared_artifacts/results\n\n')

    f.write('## Metrics\n\n')
    f.write('| case | flicker_pre | flicker_post | overlap_pre | overlap_post | animation_pre | animation_post |\n')
    f.write('| --- | ---: | ---: | ---: | ---: | ---: | ---: |\n')
    for m in metrics:
        f.write(f"| {m['case']} | {m['flicker_pre']} | {m['flicker_post']} | {m['overlap_pre']:.4f} | {m['overlap_post']:.4f} | {m['animation_pre']:.2f} | {m['animation_post']:.2f} |\n")
    f.write('\n')
    f.write('## Before / After Visuals\n')
    for m in metrics:
        pre_img = Path('Project_A_FlickerUI') / 'results' / f'screenshot_pre_{m["case"]}_annotated.png'
        post_img = Path('Project_B_SmoothUI') / 'results' / f'screenshot_post_{m["case"]}_annotated.png'
        f.write(f'### {m["case"]}\n')
        if pre_img.exists():
            f.write(f'![pre]({pre_img})\n')
        if post_img.exists():
            f.write(f'![post]({post_img})\n')
    f.write('\n')
    f.write('## Observations\n')
    f.write('- See artifacts in project results directories for screenshots and logs.\n')
    f.write('\n')
    f.write('## Rollout Recommendations\n')
    f.write('- Enable motion smoothing (interpolation) and fade transitions by default. Include reduced-motion preference.\n')

print('Comparison report generated at', root / 'compare_report.md')
