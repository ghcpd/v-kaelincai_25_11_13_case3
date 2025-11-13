from typing import Sequence

def arrange_linear(users: Sequence[dict]) -> list[dict]:
    """Return a compact inline layout that intentionally risks overlap."""
    cursor_line = []
    spacing = 26
    for index, user in enumerate(users):
        cursor_line.append(
            {
                "user": user["name"],
                "x": 20 + index * spacing,
                "y": 40 + (index % 2) * 8,
                "color": user.get("color", "#999"),
                "status": user.get("status", "idle"),
            }
        )
    return cursor_line

def cursor_positions_from_events(users: Sequence[dict], events: Sequence[dict]) -> list[dict]:
    """Return the latest cursor position for each collaborator."""
    latest = {user["name"]: user.get("position", 0) for user in users}
    for event in events:
        if event["action"] == "cursor_move":
            latest[event["user"]] = event["pos"]
        if event["action"] == "edit_start":
            latest[event["user"]] = event.get("pos", latest.get(event["user"], 0))
    return [{"user": user, "pos": pos} for user, pos in latest.items()]

def cursor_overlap_percent(layout: Sequence[dict]) -> float:
    radius = 12
    overlaps = 0
    total = 0
    for i in range(len(layout)):
        for j in range(i + 1, len(layout)):
            total += 1
            if abs(layout[i]["x"] - layout[j]["x"]) < radius:
                overlaps += 1
    if total == 0:
        return 0.0
    return round((overlaps / total) * 100, 2)
