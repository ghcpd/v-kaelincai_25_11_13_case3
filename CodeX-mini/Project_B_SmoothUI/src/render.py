from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Circle, Rectangle


def render_snapshot(
    layout: list[dict],
    cursors: list[dict],
    path: Path,
    width: int = 720,
    height: int = 280,
    annotate: bool = False,
) -> None:
    fig, ax = plt.subplots(figsize=(width / 100, height / 100), dpi=100)
    ax.set_facecolor("#050C14")
    for y in range(0, height, 60):
        ax.add_patch(Rectangle((0, y), width, 30, color="#0A1826", alpha=0.5))
    for block in layout:
        circle = Circle((block["x"], block["y"]), radius=20, color=block["color"], zorder=3)
        ax.add_patch(circle)
        ax.text(block["x"], block["y"] + 25, block["user"], color="#F5F5F5", ha="center", fontsize=9)
        ax.text(block["x"], block["y"] - 25, block["status"], color="#B0BEC5", ha="center", fontsize=7)
    for index, cursor in enumerate(cursors):
        x = min(width - 20, 40 + cursor["pos"] * 10)
        y = height - 70 - (index % 3) * 16
        circle = Circle((x, y), radius=11, edgecolor="#00F0FF", facecolor="none", linewidth=2, zorder=4)
        ax.add_patch(circle)
        ax.plot([x, x], [y - 18, y + 18], color="#00F0FF", linewidth=2)
    if annotate:
        ax.text(width - 210, 40, "Improved spacing and motion cues", color="#00F0FF", fontsize=10)
        ax.add_patch(Circle((width - 90, 80), radius=40, edgecolor="#00F0FF", facecolor="none", linewidth=2))
    ax.set_xlim(0, width)
    ax.set_ylim(0, height)
    ax.axis("off")
    path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(path, bbox_inches="tight", pad_inches=0.02)
    plt.close(fig)
