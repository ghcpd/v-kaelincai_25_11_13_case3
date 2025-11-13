# Project B - Smooth UI (Post-Enhancement)

This project contains an improved real-time collaboration UI with smooth animated avatar transitions, cursor interpolation, fade-in/out status, and layout spacing logic.

Setup:
- Create venv and install with `setup.sh` (Linux/macOS) or `setup.ps1` (Windows PowerShell)
- Run `run_tests.sh` or `run_tests.ps1` to start the server, run tests, and generate artifacts.

Artifacts:
- `results/` — JSON results and screenshots.
- `logs/` — server and test logs.

Architecture Notes:
- Backend: FastAPI mock server broadcasting events over WebSocket.
- UI: Plain HTML/CSS/JS enhanced with requestAnimationFrame-based interpolation and CSS transitions.
- Motion: Position interpolation (lerp) plus CSS transitions for opacity and transform to reduce flicker.
- Layout: Spacing algorithm offsets cursors to avoid overlap when many users are active.
- Tests: Playwright E2E tests measure flicker via frame diffs, overlap via DOM bounding boxes, and timing events via `performance.now()`.
