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


def analyze_smoothness(frames):
    moves = []
    # flatten per user track, compute variance of deltas
    user_pos = {}
    for f in frames:
        for p in f:
            user = p['user']
            if user not in user_pos: user_pos[user] = []
            user_pos[user].append(p['x'])
    for u, seq in user_pos.items():
        for i in range(1, len(seq)):
            moves.append(abs(seq[i] - seq[i-1]))
    if not moves: return {'smoothness_score': 0.0}
    avg = sum(moves)/len(moves)
    # the lower avg, the smoother; map to 0-1
    score = max(0.0, min(1.0, 1.0 - (avg/40.0)))
    return {'smoothness_score': score, 'avg_move': avg}


def test_post_smoothness():
    tc = next(t for t in TEST_CASES if t['test_id'] == 't3_rapid_cursor_motion')
    proc = Process(target=start_server, daemon=True)
    proc.start()
    time.sleep(0.5)

    with sync_playwright() as pw:
        browser = pw.chromium.launch(headless=True)
        ctx = browser.new_context()
        page = ctx.new_page()
        page.goto(BASE_URL)
        time.sleep(0.3)
        assert run_test_case(tc)

        frames = []
        for _ in range(10):
            frames.append(page.evaluate('window.__get_cursor_positions()'))
            time.sleep(0.04)

        metrics = analyze_smoothness(frames)
        out_path = os.path.join(ROOT, 'Project_B_SmoothUI', 'results', f"result_{tc['test_id']}.json")
        with open(out_path, 'w') as fh:
            json.dump({'test_id': tc['test_id'], 'metrics': metrics}, fh, indent=2)

        ss = os.path.join(ROOT, 'Project_B_SmoothUI', 'screenshots', f'screenshot_post_{tc['test_id']}_1.png')
        page.screenshot(path=ss)
        with open(os.path.join(ROOT, 'Project_B_SmoothUI', 'logs', 'log_post.txt'), 'a') as lf:
            lf.write(f"Test {tc['test_id']} metrics: {metrics}\nSS:{ss}\n")
        browser.close()
    proc.terminate()

if __name__ == '__main__':
    test_post_smoothness()
