import time
import json
import os
import requests
from multiprocessing import Process
import uvicorn
from playwright.sync_api import sync_playwright

SERVER_HOST='127.0.0.1'
SERVER_PORT=8002
BASE_URL = f'http://{SERVER_HOST}:{SERVER_PORT}'
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
with open(os.path.join(ROOT, 'test_data.json')) as fh:
    TEST_CASES = json.load(fh)


def start_server(): uvicorn.run('src.app:app', host=SERVER_HOST, port=SERVER_PORT, log_level='warning')

def run_test_case(tc):
    url = f'{BASE_URL}/broadcast'
    r = requests.post(url, json={'events': tc['event_sequence'], 'delay_ms': tc.get('simulated_network_delay_ms', 20)})
    return r.ok


def check_balance(frames):
    # make sure maximum simultaneous avatars on a single x coordinate is reasonably distributed
    from collections import defaultdict
    count_by_x = defaultdict(int)
    for f in frames:
        for p in f:
            x = round(p['x'])
            count_by_x[x] += 1
    max_collisions = max(count_by_x.values()) if count_by_x else 0
    return {'max_collisions': max_collisions}


def test_post_layout_balance():
    tc = next(t for t in TEST_CASES if t['test_id'] == 't4_multi_user_load')
    proc = Process(target=start_server, daemon=True)
    proc.start()
    time.sleep(0.7)

    with sync_playwright() as pw:
        browser = pw.chromium.launch(headless=True)
        ctx = browser.new_context()
        page = ctx.new_page()
        page.goto(BASE_URL)
        time.sleep(0.25)
        assert run_test_case(tc)
        frames = []
        for _ in range(14):
            frames.append(page.evaluate('window.__get_cursor_positions()'))
            time.sleep(0.08)

        metrics = check_balance(frames)
        out_path = os.path.join(ROOT, 'Project_B_SmoothUI', 'results', f"result_{tc['test_id']}.json")
        with open(out_path, 'w') as fh:
            json.dump({'test_id': tc['test_id'], 'metrics': metrics}, fh, indent=2)

        ss = os.path.join(ROOT, 'Project_B_SmoothUI', 'screenshots', f'screenshot_post_{tc['test_id']}_multi.png')
        page.screenshot(path=ss)
        with open(os.path.join(ROOT, 'Project_B_SmoothUI', 'logs', 'log_post.txt'), 'a') as lf:
            lf.write(f"Test {tc['test_id']} metrics: {metrics}\nSS:{ss}\n")
        browser.close()
    proc.terminate()

if __name__ == '__main__':
    test_post_layout_balance()
