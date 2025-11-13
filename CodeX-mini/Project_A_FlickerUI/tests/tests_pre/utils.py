import json
import sys
import time
import subprocess
from pathlib import Path
from typing import Sequence

import requests

PROJECT_ROOT = Path(__file__).resolve().parents[2]
SRC_PATH = PROJECT_ROOT / "src"
sys.path.insert(0, str(SRC_PATH))

from animation import animation_score, detect_flicker, transition_time  # type: ignore
from layout import arrange_linear, cursor_positions_from_events, cursor_overlap_percent  # type: ignore
from render import render_snapshot  # type: ignore

PORT = 8000
_cached_results: Sequence[dict] | None = None


def load_cases():
    with open(PROJECT_ROOT / "data" / "test_data.json", "r", encoding="utf-8") as stream:
        payload = json.load(stream)
    return payload["cases"]


def start_server() -> subprocess.Popen:
    proc = subprocess.Popen(
        [sys.executable, "mocks/mock_server.py", "--port", str(PORT)],
        cwd=PROJECT_ROOT,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
    )
    wait_for_server()
    return proc


def wait_for_server(timeout: int = 10):
    deadline = time.time() + timeout
    while time.time() < deadline:
        try:
            response = requests.get(f"http://127.0.0.1:{PORT}/cases", timeout=1)
            if response.status_code == 200:
                return
        except requests.RequestException:
            pass
        time.sleep(0.2)
    raise RuntimeError("Mock server failed to start in time")


def stop_server(proc: subprocess.Popen) -> None:
    proc.terminate()
    proc.wait(timeout=5)


def fetch_case(test_id: str) -> dict:
    response = requests.get(f"http://127.0.0.1:{PORT}/simulate/{test_id}", timeout=5)
    response.raise_for_status()
    return response.json()


def build_case_metrics(case: dict, simulation: dict) -> dict:
    layout = arrange_linear(case["initial_state"]["users"])
    cursors = cursor_positions_from_events(case["initial_state"]["users"], simulation["events"])
    overlap = cursor_overlap_percent(layout)
    flickers = detect_flicker(simulation["events"])
    score = animation_score(flickers, simulation["network_delay_ms"])
    transition = transition_time(simulation["events"])
    screenshot_path = PROJECT_ROOT / "screenshots" / f"screenshot_pre_{case['test_id']}1.png"
    render_snapshot(layout, cursors, screenshot_path)
    return {
        "test_id": case["test_id"],
        "description": case["description"],
        "latency_ms": simulation["network_delay_ms"],
        "overlap_pct": overlap,
        "flicker_count": flickers,
        "animation_score": score,
        "transition_delay_ms": transition,
        "expected_snapshot": simulation["expected_snapshot"],
    }


def collect_metrics() -> Sequence[dict]:
    global _cached_results
    if _cached_results is not None:
        return _cached_results
    server = start_server()
    time.sleep(2)
    results = []
    log_lines = []
    for case in load_cases():
        simulation = fetch_case(case["test_id"])
        time.sleep(simulation["network_delay_ms"] / 1000)
        metrics = build_case_metrics(case, simulation)
        log_lines.append(
            f"{case['test_id']}: latency={metrics['latency_ms']}ms overlap={metrics['overlap_pct']}%"
            f" flickers={metrics['flicker_count']} score={metrics['animation_score']}"
        )
        results.append(metrics)
    stop_server(server)
    (PROJECT_ROOT / "logs").mkdir(exist_ok=True)
    with open(PROJECT_ROOT / "logs" / "log_pre.txt", "w", encoding="utf-8") as log_output:
        log_output.write("\n".join(log_lines))
    (PROJECT_ROOT / "results").mkdir(exist_ok=True)
    with open(PROJECT_ROOT / "results" / "results_pre.json", "w", encoding="utf-8") as result_file:
        summary = {
            "avg_latency_ms": sum(item["latency_ms"] for item in results) / len(results),
            "avg_overlap_pct": sum(item["overlap_pct"] for item in results) / len(results),
            "avg_animation_score": sum(item["animation_score"] for item in results) / len(results),
        }
        json.dump({"cases": results, "summary": summary}, result_file, indent=2)
    _cached_results = results
    return _cached_results
