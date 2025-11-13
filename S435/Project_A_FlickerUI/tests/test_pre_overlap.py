import asyncio
import json
import time
from pathlib import Path
import httpx
from playwright.async_api import async_playwright

ROOT = Path(__file__).resolve().parent.parent
TEST_DATA = json.load(open(ROOT / 'data' / 'test_data.json'))
RESULTS_DIR = ROOT / 'results'
RESULTS_DIR.mkdir(exist_ok=True)

SERVER_URL = 'http://localhost:8000'

async def run_case(page, case):
    # send events and capture final positions
    emit_url = SERVER_URL + '/mock/emit'
    payload = {'events': case['events'], 'latency_ms': case['network'].get('latency', 30), 'jitter_ms': case['network'].get('jitter', 5), 'drop_rate': case['network'].get('drop_frames', 0.0)}
    res = httpx.post(emit_url, json=payload)
    await asyncio.sleep(1.0)
    positions = await page.evaluate('''() => {
        const ret = [];
        document.querySelectorAll('[id^="cursor-"]').forEach((el) => {
            const rect = el.getBoundingClientRect();
            const id = el.id.replace('cursor-','');
            ret.push({id, left: rect.left, top: rect.top, w: rect.width, h: rect.height});
        });
        return ret;
    }''')
    return positions

async def main():
    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=True)
        page = await browser.new_page(viewport={'width': 1200, 'height': 800})
        await page.goto(SERVER_URL)
        results = []
        # choose dual user case
        for case in TEST_DATA:
            if case['id'] == 'dual_user_simultaneous':
                pos = await run_case(page, case)
                results.append({'case_id': case['id'], 'positions': pos})
        await browser.close()
        with open(RESULTS_DIR / 'results_pre_overlap.json', 'w') as f:
            json.dump(results, f, indent=2)

if __name__ == '__main__':
    asyncio.run(main())
