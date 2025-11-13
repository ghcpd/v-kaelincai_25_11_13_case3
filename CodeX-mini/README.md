# Real-Time Collaboration UI Enhancement Evaluation

This repository delivers two Python-based UI simulations and automated test harnesses that demonstrate the **before** (Project A) and **after** (Project B) versions of a real-time collaboration indicator. Each project contains the client-side animation/layout logic, a mock server injecting event bursts or jitter, unit/end-to-end test suites, visual artifacts, logs, and structured metrics.

## Getting started

1. **Install prerequisites** (bash, Python 3.13+, `python -m venv` support).
2. **Project A** (baseline flickering experience):
   - Run `./Project_A_FlickerUI/setup.sh` to create `.venv` and install dependencies.
   - Activate the environment (`source .venv/bin/activate` or `.\.venv\Scripts\activate` on Windows).
   - Execute `./run_tests.sh` to start the mock server, run `pytest tests/tests_pre`, render screenshots, and write logs/metrics.
3. **Project B** (enhanced smooth UI):
   - Repeat the same steps inside `Project_B_SmoothUI` (setup, activate, `./run_tests.sh`).

> On Windows, run the scripts via WSL or Git Bash; alternatively run the equivalent PowerShell commands (see sections below).

### Shared commands

- `python scripts/generate_report.py` combines the project results into `results/aggregated.json`, refreshes `results/{pre,post}.json`, and writes `compare_report.md`.
- `./run_all.sh` (bash) automates the full pipeline: setup, both test suites, copying results to `results/`, and generating the report.

## Project architecture

- `Project_A_FlickerUI/src/animation.py` and `layout.py` simulate the legacy animation scoring and dense cursor placement (high flicker, intentional overlap).
- `Project_B_SmoothUI/src/animation.py` introduces `smoothness_score`, `fade_visibility`, and timing heuristics that reward motion interpolation and smoother transitions.
- Layout helpers in Project B (`arrange_responsive`) add color hierarchy, spacing, and responsive grid alignment; renderer modules use `matplotlib` for frame snapshots.
- Both mock servers (`mocks/mock_server.py`) expose `/simulate/{test_id}` endpoints; Project B's server accepts `drop_rate`, `jitter_ms`, and `latency_override` to inject frame drops and latency before sending events.
- Tests run the mock server, capture DOM-like frames, compute overlap/flicker/animation metrics, and write logs/results plus `.png` snapshots for each scenario.

## Test targets and scenarios

Canonical inputs live in `test_data.json` (copied into each project) and cover:

| Test ID | Focus | Improvement demonstrated |
| --- | --- | --- |
| `single_user` | Baseline single collaborator | Motion smoothing & flicker-free cursor motion. |
| `dual_user` | Two simultaneous editors | Color hierarchy + spacing to avoid overlap. |
| `rapid_movement` | Fast cursor swipes | Transition interpolation + fade stability under jitter. |
| `multi_user_load` | 10+ collaborators | Responsive, grid-based layout keeping avatars legible. |
| `network_jitter` | High latency/dropped frames | Animation recovery and consistent status visibility. |

Each test case defines `initial_state`, an `events` sequence, `network_delay_ms`, `expected_snapshot`, and thresholds (`max_latency_ms`, `max_overlap_pct`, `min_animation_score`). The expected UI snapshot format is `{ "users": [...], "cursor_positions": [...], "flicker_detected": bool }`.

## Mock server & network simulation

- Start a server manually: `python mocks/mock_server.py --port 8000` (Project A) or `python mocks/mock_server.py --port 8001` (Project B).
- Project B accepts query parameters: `drop_rate` (0.0‑0.5) to skip events, `jitter_ms` to add random extra delay, and `latency_override` to test large latencies. Combine these parameters to exercise the renderer under real-world network conditions.

## Test outputs

- Metrics: `Project_A_FlickerUI/results/results_pre.json`, `Project_B_SmoothUI/results/results_post.json`, plus aggregated copies under `results/`.
- Logs: `Project_A_FlickerUI/logs/log_pre.txt`, `Project_B_SmoothUI/logs/log_post.txt`.
- Visual evidence: Each project stores snapshots in `screenshots/` (e.g., `screenshot_pre_single_user1.png`, `screenshot_post_single_user_annotated.png`, and multi-user variants for layout stability).
- Comparison report: `compare_report.md` embeds selected before/after screenshots and summarizes flicker/overlap/latency/score improvements along with rollout recommendations.

## Running the suites without bash

If bash is unavailable, replicate the steps manually:

1. `python -m venv .venv` (in each project) and install dependencies via `.\.venv\Scripts\pip install -r requirements.txt`.
2. Start the mock server (`python mocks/mock_server.py --port ...`).
3. Run `.\.venv\Scripts\python.exe -m pytest tests/tests_pre` or `_post`.
4. Collect the generated files (screenshots, logs, results) and then run `python scripts/generate_report.py`.

## Limitations and next steps

- **High-latency scenarios**: While the mock server can inject jitter, the renderer currently assumes steady frame intervals; extreme jitter (>300ms) may still cause animation artifacts. Consider adding adaptive frame timers or client smoothing buffers.
- **Frame drops**: The current interpolation strategy is naive; when events are dropped, cursor heuristics jump. A production implementation should gather telemetry on dropped frames and optionally pause indicator pulses until the next confirmed update.
- **Accessibility**: Motion-heavy cues might overwhelm sensitive users. A future “reduced motion” flag could disable fade/slide transitions while keeping color cues and spacing intact.
- **Telemetry**: Roll out instrumentation hooks (flicker rate, overlap %, transition latency) so production systems can compare against the Project B metrics and alert if regressions appear.

## Rollout notes

1. Deploy Project B's animation/layout logic and monitor `results_post.json` metrics via automated smoke tests before enabling for all users.
2. Offer a reduced-motion toggle that switches to a static indicator but maintains color-coded collaborator identification.
3. Continue using the mock server's jitter/drop parameters during staging to validate resilience before production releases.
