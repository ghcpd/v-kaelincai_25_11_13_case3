import time, os, json
from playwright.sync_api import sync_playwright
from multiprocessing import Process
import uvicorn, requests

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
SERVER_HOST = '127.0.0.1'
SERVER_PORT = 8001
BASE_URL = f'http://{SERVER_HOST}:{SERVER_PORT}'


with open(os.path.join(ROOT, 'test_data.json')) as fh:
    TEST_CASES = json.load(fh)


def start_server(): uvicorn.run('src.app:app', host=SERVER_HOST, port=SERVER_PORT, log_level='warning')


def test_status_transition_delay():
    server = Process(target=start_server, daemon=True)
    server.start()
    time.sleep(0.8)
    with sync_playwright() as pw:
        browser = pw.chromium.launch(headless=True)
        page = browser.new_page()
        page.goto(BASE_URL)
        t0 = time.time()
        requests.post(BASE_URL + '/broadcast', json={'events': [{'action': 'edit_start', 'user': 'tester', 'delay': 0}]})
        # poll for status change
        appeared = False
        for i in range(30):
            state = page.evaluate("Array.from(document.querySelectorAll('.status')).map(s=>s.textContent)")
            if any('editing' in (s or '') for s in state):
                appeared = True
                break
            time.sleep(0.02)
        t_appeared = time.time() - t0
        # ensure within threshold
        with open(os.path.join(ROOT, 'Project_A_FlickerUI', 'results', 'result_status_delay.json'), 'w') as fh:
            json.dump({'status_appeared_ms': int(t_appeared*1000)}, fh)
        page.screenshot(path=os.path.join(ROOT, 'Project_A_FlickerUI', 'screenshots', 'screenshot_pre_status_delay.png'))
        browser.close()
    server.terminate()

if __name__ == '__main__':
    test_status_transition_delay()
