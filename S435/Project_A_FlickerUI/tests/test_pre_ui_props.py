import asyncio
import json
from pathlib import Path
from playwright.async_api import async_playwright

ROOT = Path(__file__).resolve().parent.parent
SERVER_URL = 'http://localhost:8000'

async def main():
    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=True)
        page = await browser.new_page()
        await page.goto(SERVER_URL)
        # create a fake user by posting to mock
        import httpx
        httpx.post(SERVER_URL + '/mock/emit', json={'events': [{'action': 'join', 'user': 'alice', 'pos': 10}], 'latency_ms': 10})
        await asyncio.sleep(0.1)
        # check transition style
        hasTransition = await page.evaluate('''() => {
            const el = document.getElementById('cursor-alice');
            if (!el) return false;
            return window.getComputedStyle(el).transition !== '';
        }''')
        print('hasTransition', hasTransition)
        assert hasTransition == False
        await browser.close()

if __name__ == '__main__':
    asyncio.run(main())
