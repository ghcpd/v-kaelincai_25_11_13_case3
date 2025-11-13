import time
import json
import os
from multiprocessing import Process
from playwright.sync_api import sync_playwright
import requests
import uvicorn

SERVER_HOST = '127.0.0.1'
SERVER_PORT = 8001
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


def test_pre_overlap():
    tc = next(t for t in TEST_CASES if t['test_id'] == 't3_rapid_cursor_motion')
    server_proc = Process(target=start_server, daemon=True)
    server_proc.start()
    time.sleep(0.8)

    with sync_playwright() as pw:
        browser = pw.chromium.launch(headless=True)
        ctx = browser.new_context()
        page = ctx.new_page()
        page.goto(BASE_URL)
        time.sleep(0.3)
        assert run_test_case(tc)
        # capture frames
        frames = []
        for _ in range(10):
            pos = page.evaluate('window.__get_cursor_positions()')
            frames.append(pos)
            time.sleep(0.05)

        # compute simple smoothness: average delta movement per frame
        moves = []
        prev = None
        for f in frames:
            if not f: continue
            cur = f[0]['x']
            if prev is not None:
                moves.append(abs(cur-prev))
            prev = cur
        avg_move = sum(moves)/len(moves) if moves else 0
        smoothness_score = 1.0 / (1.0 + (avg_move/20.0))

        out = {'test_id': tc['test_id'], 'metrics': {'smoothness_score': smoothness_score, 'avg_move': avg_move}}
        out_path = os.path.join(ROOT, 'Project_A_FlickerUI', 'results', f"result_{tc['test_id']}.json")
        with open(out_path, 'w') as fh:
            json.dump(out, fh, indent=2)

        ss = os.path.join(ROOT, 'Project_A_FlickerUI', 'screenshots', f'screenshot_pre_{tc['test_id']}_1.png')
        page.screenshot(path=ss)
        # log
        with open(os.path.join(ROOT, 'Project_A_FlickerUI', 'logs', 'log_pre.txt'), 'a') as lf:
            lf.write(f"Test {tc['test_id']} smoothness:{smoothness_score:.3f} avg_move:{avg_move:.2f}\n")
            lf.write(f"SS: {ss}\n")
        browser.close()
    server_proc.terminate()


if __name__ == '__main__':
    test_pre_overlap()
