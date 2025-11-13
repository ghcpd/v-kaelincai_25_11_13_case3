# Evaluation of GPT Models on Feature & improvement — Enhancement: Real-Time Collaboration UI

This workspace demonstrates two projects that implement a real-time collaborative editing UI: a baseline (Project A — unoptimized, flicker-prone) and an enhanced version (Project B — smooth, improved visual clarity).


Prerequisites:
- Python 3.10+
- pip
- playwright (installed via pip and `playwright install` for browsers)

Quick start (Linux/macOS/Windows Git Bash):
1. Install dependencies and browsers: `./setup.sh`
2. Run both projects tests & generate report: `./run_all.sh`

Note: On Windows PowerShell, run `.










For details on each test, see each project README in their folder.

---

## Architecture & Optimization Notes

Both projects use a lightweight FastAPI server with WebSocket endpoints for real-time updates and a `/broadcast` HTTP endpoint to inject event sequences. Differences between the projects are:

- Project A (baseline): simple immediate updates (no smoothing), resulting in flicker and potential overlap under burst updates.
- Project B (enhanced): uses transform-based animation for GPU acceleration, CSS transitions, and an anti-overlap vertical offset algorithm. Additionally, editing states fade in/out and are debounced to avoid flicker.

### Limitations & Rollout Notes
- Tests are automated with Playwright; actual behavior may vary across devices and browsers. Always validate on representative hardware.
- Consider reduced-motion accessibility flags for users who prefer minimal motion.
- For high-latency networks, an adaptive frame rate or micro-batching of updates can reduce perceived flicker at the cost of slightly less 'real-time' movement.
