## Architecture & Optimization Notes

Both projects use a lightweight FastAPI mock server exposing a `/ws` WebSocket for real-time updates and a `/broadcast` HTTP endpoint for injecting event sequences in tests. The differences:

- Project A — Baseline
  - Clients update cursor positions immediately on events, no smoothing or overlap handling.
  - This results in visible position jumps and flicker under bursty updates.

- Project B — Enhancement
  - Clients animate movement using GPU-accelerated CSS transforms with cubic-bezier easing and use an anti-overlap separation step.
  - Statuses fade-in/out and are debounced to avoid flicker.
  - We compute and set small vertical offsets to avoid avatar collisions while maintaining layout balance.

Performance considerations:
- Avoid reading DOM layout frequently; use transform rather than left/top when animating to keep operations GPU-accelerated.
- Add optional reduced-motion support and frame-rate adaptation for accessibility and low-power modes.

Limitations:
- Tests assume control of the user's browser via Playwright; results may vary across devices and OS.
- Under extremely high network jitter (delay variance > 250ms) display artifacts still occur; fallback behavior should be considered.
- Accessibility: additional options are provided to reduce motion and simplify color cues for color-blind users.
