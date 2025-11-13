import asyncio
import json
import os
import time
from pathlib import Path
from PIL import Image, ImageChops
import numpy as np
import cv2
import httpx
from playwright.async_api import async_playwright

ROOT = Path(__file__).resolve().parent.parent
TEST_DATA = json.load(open(ROOT / 'data' / 'test_data.json'))
RESULTS_DIR = ROOT / 'results'
RESULTS_DIR.mkdir(exist_ok=True)

SERVER_URL = 'http://localhost:8000'

async def run_test_case(page, case):
    # request server to emit events
    emit_url = SERVER_URL + '/mock/emit'
    events = case['events']
    payload = {'events': events, 'latency_ms': case['network'].get('latency', 30), 'jitter_ms': case['network'].get('jitter', 5), 'drop_rate': case['network'].get('drop_frames', 0.0)}
    res = httpx.post(emit_url, json=payload)
    print('emit res', res.text)
    # capture frames for a while
    frames = []
    start = time.time()
    while time.time() - start < 3.0:
        path = RESULTS_DIR / f"screenshot_pre_{case['id']}_{int((time.time()-start)*1000)}.png"
        await page.screenshot(path=str(path))
        frames.append(str(path))
        await asyncio.sleep(0.08)
    # analysis: flicker count is number of large diffs between consecutive frames
    flicker_count = 0
    diffs = []
    for i in range(1, len(frames)):
        a = cv2.imread(frames[i-1])
        b = cv2.imread(frames[i])
        d = cv2.absdiff(a, b)
        nonzero = np.count_nonzero(d)
        diffs.append(nonzero)
        if nonzero > 2000:  # threshold for flicker
            flicker_count += 1
    # overlap: check elements positions via DOM
    positions = await page.evaluate('''() => {
        const ret = [];
        document.querySelectorAll('[id^="cursor-"]').forEach((el) => {
            const rect = el.getBoundingClientRect();
            const id = el.id.replace('cursor-','');
            ret.push({id, left: rect.left, top: rect.top, w: rect.width, h: rect.height});
        });
        return ret;
    }''')
    # compute overlap percentage
    overlap_area = 0
    total_area = 1
    for i in range(len(positions)):
        for j in range(i+1, len(positions)):
            r1 = positions[i]; r2 = positions[j]
            dx = max(0, min(r1['left']+r1['w'], r2['left']+r2['w']) - max(r1['left'], r2['left']))
            dy = max(0, min(r1['top']+r1['h'], r2['top']+r2['h']) - max(r1['top'], r2['top']))
            overlap_area += dx*dy
    # total area approx viewport area
    total_area = (await page.evaluate('() => window.innerWidth')) * (await page.evaluate('() => window.innerHeight'))
    overlap_pct = overlap_area / total_area
    import statistics
    median = statistics.median(diffs) if diffs else 0
    animation_score = 1.0/(median+1.0)*100
    # gather results
    res = {
        'case_id': case['id'],
        'flicker_count': flicker_count,
        'frame_diffs': diffs,
        'overlap_pct': overlap_pct, 'positions': positions,
        'frames_captured': len(frames),
        'animation_score': animation_score
    }
    return res

async def main():
    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=True)
        page = await browser.new_page(viewport={'width': 1200, 'height': 800})
        await page.goto(SERVER_URL)
        results = []
        for case in TEST_DATA:
            r = await run_test_case(page, case)
            results.append(r)
        await browser.close()
        # write results
        with open(RESULTS_DIR / 'results_pre.json', 'w') as f:
            json.dump(results, f, indent=2)

if __name__ == '__main__':
    asyncio.run(main())
