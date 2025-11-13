import asyncio
import json
from pathlib import Path
import time
import httpx
from playwright.async_api import async_playwright

ROOT = Path(__file__).resolve().parent.parent
TEST_DATA = json.load(open(ROOT / 'data' / 'test_data.json'))
SERVER_URL = 'http://localhost:8000'

async def main():
    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=True)
        page = await browser.new_page()
        await page.goto(SERVER_URL)
        # pick a case
        case = next((c for c in TEST_DATA if c['id'] == 'single_user'), None)
        if not case:
            return
        # ensure test variable
        await page.evaluate('window.__lastStatusChangeTime = 0;')
        t0 = await page.evaluate('() => performance.now()')
        # send event
        emit_url = SERVER_URL + '/mock/emit'
        payload = {'events': [{'action': 'edit_start', 'user': 'alice', 'pos': 15}], 'latency_ms': 30}
        res = httpx.post(emit_url, json=payload)
        # wait and read timestamp
        await asyncio.sleep(0.5)
        t1 = await page.evaluate('() => window.__lastStatusChangeTime')
        delta = t1 - t0
        print('delta pre', delta)
        with open(ROOT / 'results' / 'log_pre.txt', 'w') as f:
            f.write(f'delta_pre_ms: {delta}\n')
        await browser.close()

if __name__ == '__main__':
    asyncio.run(main())
