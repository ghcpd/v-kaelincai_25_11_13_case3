from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Circle, Rectangle


def render_snapshot(layout: list[dict], cursors: list[dict], path: Path, width: int = 640, height: int = 240) -> None:
    fig, ax = plt.subplots(figsize=(width / 100, height / 100), dpi=100)
    ax.set_facecolor("#0D1117")
    ax.add_patch(Rectangle((0, 0), width, height, fill=False, edgecolor="#30363D", linewidth=2))
    for block in layout:
        circle = Circle((block["x"], block["y"]), radius=12, color=block["color"], zorder=3)
        ax.add_patch(circle)
        ax.text(block["x"], block["y"] + 18, block["user"], color="#FFFFFF", ha="center", va="center", fontsize=8)
        ax.text(block["x"], block["y"] - 20, block["status"], color="#BBBBBB", ha="center", va="center", fontsize=6)
    for cursor in cursors:
        x = 60 + cursor["pos"] * 9
        y = height - 40
        ax.add_patch(Circle((x, y), radius=10, edgecolor="#F1C40F", facecolor="none", linewidth=2, zorder=4))
        ax.plot([x, x], [y - 15, y + 15], color="#F1C40F", linewidth=2)
    ax.set_xlim(0, width)
    ax.set_ylim(0, height)
    ax.axis("off")
    path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(path, bbox_inches="tight", pad_inches=0.02)
    plt.close(fig)
