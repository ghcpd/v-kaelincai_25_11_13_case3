from typing import Sequence

def arrange_responsive(users: Sequence[dict], width: int = 640, height: int = 240) -> list[dict]:
    columns = min(4, max(1, len(users)))
    spacing_x = width // columns
    spacing_y = 60
    layout = []
    for idx, user in enumerate(users):
        col = idx % columns
        row = idx // columns
        layout.append(
            {
                "user": user["name"],
                "x": 40 + col * spacing_x,
                "y": 40 + row * spacing_y,
                "color": user.get("color", "#8AC6FF"),
                "status": user.get("status", "idle"),
            }
        )
    return layout

def cursor_positions(users: Sequence[dict], events: Sequence[dict], spacing: int = 12) -> list[dict]:
    latest = {user["name"]: user.get("position", spacing) for user in users}
    for event in events:
        if event["action"] == "cursor_move":
            latest[event["user"]] = event["pos"]
    sorted_positions = [
        {"user": user, "pos": position + spacing * idx} for idx, (user, position) in enumerate(latest.items())
    ]
    return sorted_positions

def overlap_percent(layout: Sequence[dict]) -> float:
    radius = 14
    overlaps = 0
    total = 0
    for i in range(len(layout)):
        for j in range(i + 1, len(layout)):
            total += 1
            if abs(layout[i]["x"] - layout[j]["x"]) < radius * 1.25 and abs(layout[i]["y"] - layout[j]["y"]) < radius:
                overlaps += 1
    return round((overlaps / total) * 100, 2) if total else 0.0
