# Project A - Flicker UI (Pre-Enhancement)

This project contains a minimal, intentionally unoptimized real-time collaboration UI that demonstrates flicker and cursor overlap issues.

Setup:
- Create venv and install with `setup.sh` (Linux/macOS) or `setup.ps1` (Windows PowerShell)
- Run `run_tests.sh` or `run_tests.ps1` to start the server, run tests, and generate artifacts.

Artifacts:
- `results/` — JSON results and screenshots.
- `logs/` — server and test logs.

Architecture Notes:
- Backend: FastAPI with WebSocket broadcast as a mock realtime server.
- UI: Plain HTML/CSS/JS (no animation smoothing).
- Animation: No interpolation; DOM positions set instantly, causing flicker.
- Tests: Playwright-driven E2E tests capture screenshots and compute pixel diffs for flicker detection.
