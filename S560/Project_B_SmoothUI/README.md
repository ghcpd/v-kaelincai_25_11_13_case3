# Project B — Enhanced Smooth UI

This project shows the improved UI with smooth avatar and cursor transitions, overlap avoidance, and fade-in/out status messages for clarity during concurrent editing.

How to run:
1. From the project directory, run `bash setup.sh` to create a virtualenv and install dependencies.
2. Start the server or run tests with `bash run_tests.sh`.

Files to review:
- `src/static/client.js` contains the improved animation logic using CSS transforms and anti-overlap heuristics.
- `styles.css` contains color hierarchy, balanced layout, and transitions.

Notes:
- The server includes `/broadcast` to inject event sequences and jitter for testing.
- The UI uses style transitions and setTimeout to fade status messages and manage active states.
