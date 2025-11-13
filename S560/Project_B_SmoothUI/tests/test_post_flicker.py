import time
import json
import os
import requests
from multiprocessing import Process
import uvicorn
from playwright.sync_api import sync_playwright

SERVER_HOST = '127.0.0.1'
SERVER_PORT = 8002
BASE_URL = f'http://{SERVER_HOST}:{SERVER_PORT}'
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))

with open(os.path.join(ROOT, 'test_data.json')) as fh:
    TEST_CASES = json.load(fh)


def start_server():
    uvicorn.run('src.app:app', host=SERVER_HOST, port=SERVER_PORT, log_level='warning')


def run_test_case(tc):
    url = f'{BASE_URL}/broadcast'
    response = requests.post(url, json={'events': tc['event_sequence'], 'delay_ms': tc.get('simulated_network_delay_ms', 20)})
    return response.ok


def analyze(frames):
    # compute flicker and overlap
    flickers = 0
    overlap = 0
    for i in range(1, len(frames)):
        prev = {p['user']: p for p in frames[i-1]}
        cur = {p['user']: p for p in frames[i]}
        for uid in set(list(prev.keys()) + list(cur.keys())):
            if uid not in prev or uid not in cur:
                flickers += 1
        for a in frames[i]:
            for b in frames[i]:
                if a['user'] >= b['user']: continue
                ax1, ay1, ax2, ay2 = a['x'], a['y'], a['x'] + a['width'], a['y'] + a['height']
                bx1, by1, bx2, by2 = b['x'], b['y'], b['x'] + b['width'], b['y'] + b['height']
                interw = max(0, min(ax2, bx2) - max(ax1, bx1))
                interh = max(0, min(ay2, by2) - max(ay1, by1))
                inter = interw * interh
                if inter > 0:
                    overlap += 1
    return {'flicker_count': flickers, 'overlap_count': overlap}


def test_post_flicker():
    tc = next(t for t in TEST_CASES if t['test_id'] == 't2_dual_simultaneous')
    # start server
    proc = Process(target=start_server, daemon=True)
    proc.start()
    time.sleep(0.6)

    with sync_playwright() as pw:
        browser = pw.chromium.launch(headless=True)
        contexts = [browser.new_context() for _ in range(2)]
        pages = [c.new_page() for c in contexts]
        for page in pages: page.goto(BASE_URL)
        time.sleep(0.4)
        assert run_test_case(tc)

        frames = []
        for _ in range(8):
            tick = []
            for pg in pages:
                pos = pg.evaluate('window.__get_cursor_positions()')
                tick.extend(pos)
            frames.append(tick)
            time.sleep(0.12)

        metrics = analyze(frames)
        out_path = os.path.join(ROOT, 'Project_B_SmoothUI', 'results', f"result_{tc['test_id']}.json")
        with open(out_path, 'w') as fh:
            json.dump({'test_id': tc['test_id'], 'metrics': metrics}, fh, indent=2)

        ss = os.path.join(ROOT, 'Project_B_SmoothUI', 'screenshots', f'screenshot_post_{tc['test_id']}_1.png')
        pages[0].screenshot(path=ss)
        with open(os.path.join(ROOT, 'Project_B_SmoothUI', 'logs', 'log_post.txt'), 'a') as lf:
            lf.write(f"Test {tc['test_id']} metrics: {metrics}\nSS:{ss}\n")
        browser.close()
    proc.terminate()


if __name__ == '__main__':
    test_post_flicker()
