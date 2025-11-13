from PIL import Image, ImageDraw
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent
results = ROOT / 'results'
results.mkdir(exist_ok=True)
res_files = list(results.glob('results_post*.json'))
if not res_files:
    print('No results json found')
    exit(0)

for rf in res_files:
    data = json.load(open(rf))
    for entry in data:
        case = entry['case_id']
        # find last screenshot for case
        imgs = sorted(results.glob(f'screenshot_post_{case}_*.png'))
        if not imgs:
            continue
        img = Image.open(imgs[-1]).convert('RGBA')
        draw = ImageDraw.Draw(img)
        for pos in entry.get('positions', []):
            x = pos['left'] + pos['w']/2
            y = pos['top'] + pos['h']/2
            r = max(pos['w'], pos['h'])
            draw.ellipse((x-r, y-r, x+r, y+r), outline='red', width=4)
            draw.text((x+r+4, y-r), pos['id'], fill='red')
        out = results / f'screenshot_post_{case}_annotated.png'
        img.save(out)
        print('Annotated', out)
