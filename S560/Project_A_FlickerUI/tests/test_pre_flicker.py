import time
import json
import os
import threading
import subprocess
import sys
import requests
import uvicorn
from playwright.sync_api import sync_playwright
from multiprocessing import Process

SERVER_HOST = '127.0.0.1'
SERVER_PORT = 8001
BASE_URL = f'http://{SERVER_HOST}:{SERVER_PORT}'
WS_URL = f'ws://{SERVER_HOST}:{SERVER_PORT}/ws'

# Load test data (shared)
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
with open(os.path.join(ROOT, 'test_data.json')) as fh:
    TEST_CASES = json.load(fh)


def start_server():
    # Launch server as subprocess
    uvicorn.run('src.app:app', host=SERVER_HOST, port=SERVER_PORT, log_level='warning')


def run_test_case(tc):
    # POST to /broadcast for event injection
    url = f'{BASE_URL}/broadcast'
    response = requests.post(url, json={'events': tc['event_sequence'], 'delay_ms': tc.get('simulated_network_delay_ms', 20)})
    return response.ok


def analyze_frames(frames):
    # frames: list of pos arrays
    flicker_count = 0
    overlap_violations = 0

    for i in range(1, len(frames)):
        prev = {p['user']: p for p in frames[i-1]}
        cur = {p['user']: p for p in frames[i]}
        # flicker detection: if any user present in prev but missing in cur or vice versa
        for uid in set(list(prev.keys()) + list(cur.keys())):
            if uid not in prev or uid not in cur:
                flicker_count += 1
        # overlap check
        # compute pairwise overlap in pixels
        for a in frames[i]:
            for b in frames[i]:
                if a['user'] >= b['user']: continue
                ax1, ay1, ax2, ay2 = a['x'], a['y'], a['x'] + a['width'], a['y'] + a['height']
                bx1, by1, bx2, by2 = b['x'], b['y'], b['x'] + b['width'], b['y'] + b['height']
                interw = max(0, min(ax2, bx2) - max(ax1, bx1))
                interh = max(0, min(ay2, by2) - max(ay1, by1))
                inter = interw * interh
                if inter > 0:
                    overlap_violations += 1
    return {'flicker_count': flicker_count, 'overlap_violations': overlap_violations}


def test_pre_flicker_and_overlap():
    # choose test t2
    tc = next(t for t in TEST_CASES if t['test_id'] == 't2_dual_simultaneous')
    # start server in separate process
    server_proc = Process(target=start_server, daemon=True)
    server_proc.start()
    time.sleep(0.7)

    # Launch browser and connect 2 clients
    with sync_playwright() as pw:
        browser = pw.chromium.launch(headless=True)
        contexts = [browser.new_context() for _ in range(2)]
        pages = [c.new_page() for c in contexts]
        for page in pages:
            page.goto(BASE_URL)
        time.sleep(0.4)

        # Play the sequence via /broadcast
        assert run_test_case(tc)

        # capture frames for some period — combine positions across both contexts
        combined_frames = []
        for _ in range(8):
            tick_positions = []
            for pg in pages:
                pos = pg.evaluate('window.__get_cursor_positions()')
                tick_positions.extend(pos)
            combined_frames.append(tick_positions)
            time.sleep(0.12)

        metrics = analyze_frames(combined_frames)
        # dump results
        out = {'test_id': tc['test_id'], 'metrics': metrics}
        out_path = os.path.join(ROOT, 'Project_A_FlickerUI', 'results', f"result_{tc['test_id']}.json")
        with open(out_path, 'w') as fh:
            json.dump(out, fh, indent=2)

        # take screenshot
        ss_path = os.path.join(ROOT, 'Project_A_FlickerUI', 'screenshots', f"screenshot_pre_{tc['test_id']}_1.png")
        pages[0].screenshot(path=ss_path)
        # write a short log
        with open(os.path.join(ROOT, 'Project_A_FlickerUI', 'logs', 'log_pre.txt'), 'a') as lf:
            lf.write(f"Test {tc['test_id']} metrics: {metrics}\n")
            lf.write(f"SS: {ss_path}\n")

        # close
        browser.close()
    server_proc.terminate()


if __name__ == '__main__':
    test_pre_flicker_and_overlap()
