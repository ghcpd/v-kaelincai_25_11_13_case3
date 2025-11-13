# Evaluation of GPT Models on Feature & improvement — Enhancement: Real-Time Collaboration UI Enhancement

This workspace contains two projects showing a pre-enhancement (Project_A_FlickerUI) and a post-enhancement (Project_B_SmoothUI) implementation of a real-time collaboration UI, plus automated tests, mock server, and compare tools.

Follow README in each project for running locally. Run `run_all.sh` to execute both test suites and build the comparison report.

## Test scenarios
- Visual flicker detection: capture successive frames and compute pixel diffs; flicker count is number of frames where diffs exceed a threshold.
- Overlapping cursor behavior: compute bounding boxes for cursors and measure overlap area as percentage of screen.
- Editing status transitions: measure time between an `edit_start` event and visible status change using `performance.now()`.
- Multi-user presence: spawn 10+ simultaneous cursor updates and measure layout balance and overlap.

## Message format
- Example input payloads sent to `/mock/emit`:
    - {"action":"cursor_move","user":"maria","pos":45}
    - {"action":"edit_start","user":"maria"}
    - {"events": [{"action":"cursor_move","user":"maria","pos":45, "delay":80}], "latency_ms":30, "jitter_ms":5}

## Acceptance criteria
- Flicker rate ≤ 1 per 100 updates under normal latency.
- Cursor overlap ≤ 5% pixel collision threshold.
- Editing status transition delay ≤ 200ms median.
- Layout remains visually balanced under 10+ concurrent users.

## Output artifacts
- results_pre.json / results_post.json — aggregated metrics.
- logs/*.txt — server/test logs.
- screenshots/ — screenshot_pre_* and screenshot_post_* annotated images.
- compare_report.md — summary and comparison.
\n\nAcceptance Criteria:\n- Flicker rate ≤ 1 per 100 updates under normal latency.\n- Cursor overlap ≤ 5% pixel collision threshold.\n- Editing status transition delay ≤ 200ms median.\n- Layout remains visually balanced under 10+ concurrent users.\n\nSee `compare_report.md` for results and rollout recommendations.
