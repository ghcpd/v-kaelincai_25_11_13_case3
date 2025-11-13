from typing import Sequence

def smoothness_score(events: Sequence[dict], latency_ms: int) -> int:
    """Score that rewards interpolation and penalizes flicker-like jumps."""
    flicker_count = sum(
        1
        for previous, current in zip(events, events[1:])
        if previous.get("action") == "cursor_move"
        and current.get("action") == "cursor_move"
        and abs(current["pos"] - previous["pos"]) > 8
    )
    transition_penalty = max(0, (latency_ms - 140) // 12)
    score = max(55, 100 - flicker_count * 9 - transition_penalty)
    return score

def transition_latency(events: Sequence[dict]) -> int:
    timestamps = [event["timestamp"] for event in events if "timestamp" in event]
    if len(timestamps) < 2:
        return 0
    intervals = [b - a for a, b in zip(timestamps, timestamps[1:])]
    return int(sum(intervals) / len(intervals))

def fade_visibility(events: Sequence[dict]) -> float:
    edits = sum(1 for event in events if event["action"] in {"edit_start", "edit_end"})
    moves = sum(1 for event in events if event["action"] == "cursor_move")
    score = (edits * 2 + 1) / (max(1, moves + edits) + 1)
    return min(1.0, score)
