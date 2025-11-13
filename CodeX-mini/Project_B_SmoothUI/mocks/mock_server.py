from pathlib import Path
import json
import argparse
import random
from fastapi import FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware

app = FastAPI(title="Project B SmoothUI Mock Server")
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["GET"],
    allow_headers=["*"],
)

BASE_PATH = Path(__file__).resolve().parents[1]

def load_cases():
    with open(BASE_PATH / "data" / "test_data.json", "r", encoding="utf-8") as f:
        payload = json.load(f)
    return {case["test_id"]: case for case in payload["cases"]}

CASES = load_cases()

@app.get("/cases")
def list_cases():
    return [{"test_id": test_id, "description": case["description"]} for test_id, case in CASES.items()]

@app.get("/cases/{test_id}")
def case_detail(test_id: str):
    if test_id not in CASES:
        raise HTTPException(status_code=404, detail="Test case not found")
    return CASES[test_id]

@app.get("/simulate/{test_id}")
def simulate_events(
    test_id: str,
    drop_rate: float = Query(0.0, ge=0.0, le=0.5),
    jitter_ms: int = Query(0, ge=0),
    latency_override: int | None = None,
):
    if test_id not in CASES:
        raise HTTPException(status_code=404, detail="Test case missing")
    case = CASES[test_id]
    jittered_events = []
    for event in case["events"]:
        if random.random() < drop_rate:
            continue
        delay = jitter_ms * random.random()
        jittered = event.copy()
        jittered["simulated_delay_ms"] = int(delay)
        jittered_events.append(jittered)
    latency = latency_override if latency_override is not None else case["network_delay_ms"]
    return {
        "events": jittered_events,
        "network_delay_ms": latency,
        "applied_drop_rate": drop_rate,
        "expected_snapshot": case["expected_snapshot"],
    }

def main():
    parser = argparse.ArgumentParser(description="Mock server for Project B SmoothUI")
    parser.add_argument("--port", type=int, default=8001)
    args = parser.parse_args()
    import uvicorn
    uvicorn.run(app, host="127.0.0.1", port=args.port, log_level="warning")

if __name__ == "__main__":
    main()
