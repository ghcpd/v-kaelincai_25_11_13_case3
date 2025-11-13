# Project A — Baseline Flicker UI

This project demonstrates a baseline unoptimized real-time collaboration UI. The client updates cursor positions immediately without smoothing, which can cause flicker and overlapping avatars under bursty updates.

How to run:
1. From the project directory, run `bash setup.sh` to create a virtualenv and install dependencies.
2. Start the server or run tests with `bash run_tests.sh`.

Test outputs:
- `results/` contains JSON metrics produced by the tests.
- `screenshots/` contains captured screenshots from tests.
- `logs/` contains logging traces during server/test runs.

Notes:
- The server includes `/broadcast` endpoint to inject event sequences for tests.
- The client uses immediate updates (no animation) to replicate flicker behavior.
