import asyncio
import json
from pathlib import Path
import httpx
from playwright.async_api import async_playwright

ROOT = Path(__file__).resolve().parent.parent
TEST_DATA = json.load(open(ROOT / 'data' / 'test_data.json'))
RESULTS_DIR = ROOT / 'results'
RESULTS_DIR.mkdir(exist_ok=True)

SERVER_URL = 'http://localhost:8000'

async def run_layout_test(page, case):
    emit_url = SERVER_URL + '/mock/emit'
    payload = {'events': case['events'], 'latency_ms': case['network'].get('latency', 30), 'jitter_ms': case['network'].get('jitter', 5), 'drop_rate': case['network'].get('drop_frames', 0.0)}
    res = httpx.post(emit_url, json=payload)
    # wait for layout to settle
    await asyncio.sleep(1.2)
    positions = await page.evaluate('''() => {
        const arr = [];
        document.querySelectorAll('[id^="cursor-"]').forEach((el)=>{
            const rect = el.getBoundingClientRect();
            arr.push({id: el.id.replace('cursor-',''), left: rect.left, top: rect.top, w: rect.width, h: rect.height});
        });
        return arr;
    }''')
    return positions

async def main():
    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=True)
        page = await browser.new_page(viewport={'width': 1200, 'height': 800})
        await page.goto(SERVER_URL)
        results = []
        for case in TEST_DATA:
            if case['id'] == 'multi_user_load':
                positions = await run_layout_test(page, case)
                results.append({'case_id': case['id'], 'positions': positions})
        await browser.close()
        with open(RESULTS_DIR / 'results_post_layout.json', 'w') as f:
            json.dump(results, f, indent=2)

if __name__ == '__main__':
    asyncio.run(main())
