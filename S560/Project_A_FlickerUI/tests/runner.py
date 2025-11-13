import json, os, time, requests
from multiprocessing import Process
import uvicorn
from playwright.sync_api import sync_playwright

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
SERVER_HOST = '127.0.0.1'
SERVER_PORT = 8001
BASE_URL = f'http://{SERVER_HOST}:{SERVER_PORT}'

with open(os.path.join(ROOT, 'test_data.json')) as fh:
    TEST_CASES = json.load(fh)


def start_server():
    uvicorn.run('src.app:app', host=SERVER_HOST, port=SERVER_PORT, log_level='warning')


def run_case(tc):
    url = BASE_URL + '/broadcast'
    requests.post(url, json={'events': tc['event_sequence'], 'delay_ms': tc.get('simulated_network_delay_ms', 20)})


def eval_case(tc, page):
    frames = []
    for _ in range(8):
        frames.append(page.evaluate('window.__get_cursor_positions()'))
        time.sleep(0.12)
    # compute simple metrics
    flicker = 0
    overlaps = 0
    for i in range(1, len(frames)):
        prev = {p['user']: p for p in frames[i-1]}
        cur = {p['user']: p for p in frames[i]}
        for u in set(list(prev.keys()) + list(cur.keys())):
            if u not in prev or u not in cur: flicker += 1
        for a in frames[i]:
            for b in frames[i]:
                if a['user'] >= b['user']: continue
                ax1, ay1, ax2, ay2 = a['x'], a['y'], a['x'] + a['width'], a['y'] + a['height']
                bx1, by1, bx2, by2 = b['x'], b['y'], b['x'] + b['width'], b['y'] + b['height']
                interw = max(0, min(ax2, bx2) - max(ax1, bx1))
                interh = max(0, min(ay2, by2) - max(ay1, by1))
                inter = interw * interh
                if inter > 0: overlaps += 1
    return {'flicker_count': flicker, 'overlap_count': overlaps}


def main():
    server_proc = Process(target=start_server, daemon=True)
    server_proc.start()
    time.sleep(0.7)
    with sync_playwright() as pw:
        browser = pw.chromium.launch(headless=True)
        ctx = browser.new_context()
        page = ctx.new_page()
        page.goto(BASE_URL)
        time.sleep(0.3)
        for tc in TEST_CASES:
            run_case(tc)
            metrics = eval_case(tc, page)
            out = {'test_id': tc['test_id'], 'metrics': metrics}
            with open(os.path.join(ROOT, 'Project_A_FlickerUI', 'results', f"result_{tc['test_id']}.json"), 'w') as fh:
                json.dump(out, fh, indent=2)
            ss = os.path.join(ROOT, 'Project_A_FlickerUI', 'screenshots', f'screenshot_pre_{tc['test_id']}_1.png')
            page.screenshot(path=ss)
            with open(os.path.join(ROOT, 'Project_A_FlickerUI', 'logs', 'log_pre.txt'), 'a') as lf:
                lf.write(f"{tc['test_id']} {metrics}\n")
        browser.close()
    server_proc.terminate()

if __name__ == '__main__':
    main()
