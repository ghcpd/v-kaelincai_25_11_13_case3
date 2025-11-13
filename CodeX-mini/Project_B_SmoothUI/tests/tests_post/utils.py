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

from animation import fade_visibility, smoothness_score, transition_latency  # type: ignore
from layout import arrange_responsive, cursor_positions, overlap_percent  # type: ignore
from render import render_snapshot  # type: ignore

PORT = 8001
_cache: Sequence[dict] | None = None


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


def fetch_case(test_id: str, drop_rate: float, jitter: int, latency_override: int) -> dict:
    response = requests.get(
        f"http://127.0.0.1:{PORT}/simulate/{test_id}",
        timeout=6,
        params={
            "drop_rate": drop_rate,
            "jitter_ms": jitter,
            "latency_override": latency_override,
        },
    )
    response.raise_for_status()
    return response.json()


def build_case_metrics(case: dict, simulation: dict) -> dict:
    layout = arrange_responsive(case["initial_state"]["users"])
    cursors = cursor_positions(case["initial_state"]["users"], simulation["events"])
    overlap = overlap_percent(layout)
    score = smoothness_score(simulation["events"], simulation["network_delay_ms"])
    transition = transition_latency(simulation["events"])
    fade = fade_visibility(simulation["events"])
    screenshot_path = PROJECT_ROOT / "screenshots" / f"screenshot_post_{case['test_id']}1.png"
    render_snapshot(layout, cursors, screenshot_path)
    render_snapshot(layout, cursors, PROJECT_ROOT / "screenshots" / f"screenshot_post_{case['test_id']}_multi.png", height=320)
    render_snapshot(
        layout,
        cursors,
        PROJECT_ROOT / "screenshots" / f"screenshot_post_{case['test_id']}_annotated.png",
        annotate=True,
    )
    return {
        "test_id": case["test_id"],
        "bt_description": case["description"],
        "latency_ms": simulation["network_delay_ms"],
        "drop_rate": simulation.get("applied_drop_rate", 0.0),
        "overlap_pct": overlap,
        "animation_score": score,
        "transition_delay_ms": transition,
        "fade_visibility": fade,
        "expected_snapshot": simulation["expected_snapshot"],
    }


def collect_metrics() -> Sequence[dict]:
    global _cache
    if _cache is not None:
        return _cache
    server = start_server()
    time.sleep(1)
    results = []
    log_lines = []
    for case in load_cases():
        drop = 0.08 if case["test_id"] == "multi_user_load" else 0.04
        jitter = case["network_delay_ms"] // 2
        latency_override = case["network_delay_ms"] + 25
        simulation = fetch_case(case["test_id"], drop, jitter, latency_override)
        time.sleep(simulation["network_delay_ms"] / 1500)
        metrics = build_case_metrics(case, simulation)
        log_lines.append(
            f"{case['test_id']}: latency={metrics['latency_ms']}ms overlap={metrics['overlap_pct']}%"
            f" drop={metrics['drop_rate']:.2f} score={metrics['animation_score']}"
        )
        results.append(metrics)
    stop_server(server)
    (PROJECT_ROOT / "logs").mkdir(exist_ok=True)
    with open(PROJECT_ROOT / "logs" / "log_post.txt", "w", encoding="utf-8") as log_output:
        log_output.write("\n".join(log_lines))
    (PROJECT_ROOT / "results").mkdir(exist_ok=True)
    with open(PROJECT_ROOT / "results" / "results_post.json", "w", encoding="utf-8") as result_file:
        summary = {
            "avg_latency_ms": sum(item["latency_ms"] for item in results) / len(results),
            "avg_overlap_pct": sum(item["overlap_pct"] for item in results) / len(results),
            "avg_animation_score": sum(item["animation_score"] for item in results) / len(results),
            "avg_fade_visibility": sum(item["fade_visibility"] for item in results) / len(results),
        }
        json.dump({"cases": results, "summary": summary}, result_file, indent=2)
    _cache = results
    return _cache
