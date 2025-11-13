from typing import Sequence

def detect_flicker(events: Sequence[dict]) -> int:
    """Count abrupt jumps between consecutive cursor_move events."""
    positions = [event["pos"] for event in events if event["action"] == "cursor_move" and "pos" in event]
    flickers = 0
    for previous, current in zip(positions, positions[1:]):
        if abs(current - previous) > 12:
            flickers += 1
    return flickers

def animation_score(flicker_count: int, latency_ms: int) -> int:
    """Simplified animation scoring penalizing flicker and latency."""
    penalty = flicker_count * 12 + max(0, (latency_ms - 150) // 10)
    return max(40, 100 - penalty)

def transition_time(events: Sequence[dict]) -> int:
    """Estimate median transition duration between recorded timestamps."""
    timestamps = [event["timestamp"] for event in events if "timestamp" in event]
    if len(timestamps) < 2:
        return 0
    deltas = [abs(b - a) for a, b in zip(timestamps, timestamps[1:])]
    return int(sorted(deltas)[len(deltas) // 2])
