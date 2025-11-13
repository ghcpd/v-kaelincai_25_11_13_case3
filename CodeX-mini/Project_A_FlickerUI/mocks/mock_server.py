from pathlib import Path
import json
import argparse
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware

app = FastAPI(title="Project A Flicker Mock Server")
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
def simulate_events(test_id: str):
    if test_id not in CASES:
        raise HTTPException(status_code=404, detail="Test case missing")
    case = CASES[test_id]
    return {
        "events": case["events"],
        "network_delay_ms": case["network_delay_ms"],
        "expected_snapshot": case["expected_snapshot"],
    }

def main():
    parser = argparse.ArgumentParser(description="Mock server for Project A FlickerUI")
    parser.add_argument("--port", type=int, default=8000)
    args = parser.parse_args()
    import uvicorn
    uvicorn.run(app, host="127.0.0.1", port=args.port, log_level="warning")

if __name__ == "__main__":
    main()
