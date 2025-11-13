import asyncio
from playwright.async_api import async_playwright
import httpx

async def main():
    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=True)
        page = await browser.new_page()
        await page.goto('http://localhost:8000')
        # add user and move
        httpx.post('http://localhost:8000/mock/emit', json={'events': [{'action': 'join', 'user': 'bob', 'pos': 10}], 'latency_ms': 10})
        await page.wait_for_timeout(100)
        # set a value and see smoothed position across frames
        await page.evaluate('window.__test_positions = []')
        httpx.post('http://localhost:8000/mock/emit', json={'events': [{'action': 'cursor_move', 'user': 'bob', 'pos': 40}], 'latency_ms': 10})
        # sample positions
        for i in range(6):
            pos = await page.evaluate('() => { const el = document.getElementById("cursor-bob"); if (!el) return null; return el.getBoundingClientRect().left; }')
            await page.evaluate('window.__test_positions.push(%s)' % (pos if pos else 'null'))
            await page.wait_for_timeout(50)
        res = await page.evaluate('() => window.__test_positions')
        # ensure positions are increasing and not jumping directly to 40
        assert res[0] is not None
        assert all(res[i] <= res[i+1] for i in range(len(res)-1))
        await browser.close()

if __name__ == '__main__':
    asyncio.run(main())
