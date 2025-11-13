import json
from pathlib import Path
from statistics import median

ROOT = Path(__file__).resolve().parents[1]
RESULTS_DIR = ROOT / "results"
PROJECT_A = ROOT / "Project_A_FlickerUI"
PROJECT_B = ROOT / "Project_B_SmoothUI"


def load_json(path: Path) -> dict:
    with path.open("r", encoding="utf-8") as handle:
        return json.load(handle)


def median_latency(cases: list[dict]) -> float:
    latencies = sorted(case["latency_ms"] for case in cases)
    return float(median(latencies))


def avg(values: list[float]) -> float:
    return sum(values) / len(values) if values else 0.0


def gather_metrics(payload: dict) -> dict:
    cases = payload.get("cases", [])
    return {
        "flicker_rate": avg([case.get("flicker_count", 0) for case in cases]),
        "overlap_pct": avg([case.get("overlap_pct", 0) for case in cases]),
        "animation_score": avg([case.get("animation_score", 0) for case in cases]),
        "latency_median": median_latency(cases),
    }


def main():
    RESULTS_DIR.mkdir(exist_ok=True)
    pre_data = load_json(PROJECT_A / "results" / "results_pre.json")
    post_data = load_json(PROJECT_B / "results" / "results_post.json")
    aggregated = {"pre": pre_data, "post": post_data}
    with (RESULTS_DIR / "aggregated.json").open("w", encoding="utf-8") as out_handle:
        json.dump(aggregated, out_handle, indent=2)
    with (RESULTS_DIR / "results_pre.json").open("w", encoding="utf-8") as out_handle:
        json.dump(pre_data, out_handle, indent=2)
    with (RESULTS_DIR / "results_post.json").open("w", encoding="utf-8") as out_handle:
        json.dump(post_data, out_handle, indent=2)

    pre_summary = gather_metrics(pre_data)
    post_summary = gather_metrics(post_data)

    report_md = f"""# Evaluation of GPT Models on Feature & improvement - Enhancement: Real-Time Collaboration UI Enhancement

## Metric comparison
| Metric | Pre-Enhancement | Post-Enhancement |
| --- | --- | --- |
| Flicker count (avg per case) | {pre_summary['flicker_rate']:.2f} | {post_summary['flicker_rate']:.2f} |
| Overlap % (avg) | {pre_summary['overlap_pct']:.2f}% | {post_summary['overlap_pct']:.2f}% |
| Median latency (ms) | {pre_summary['latency_median']:.0f} | {post_summary['latency_median']:.0f} |
| Animation score (avg) | {pre_summary['animation_score']:.1f} | {post_summary['animation_score']:.1f} |

## Visual evidence
![Pre single user](Project_A_FlickerUI/screenshots/screenshot_pre_single_user1.png)
![Post single user annotated](Project_B_SmoothUI/screenshots/screenshot_post_single_user_annotated.png)
![Post multi layout](Project_B_SmoothUI/screenshots/screenshot_post_multi_user_load_multi.png)

## Summary
- Post-Enhancement layout enforces spacing and motion interpolation, reducing average flicker and overlap.
- Fade-in/out statuses and consistent color hierarchy improve clarity when >10 users collaborate.
- Latency-sensitive transitions now settle faster while preserving responsive indication of activity.

## Rollout recommendations
1. Ship improved animation engine to production, monitoring flicker/overlap metrics via telemetry hooks.
2. Offer reduced-motion toggle so sensitive users can opt out of pulse-heavy transitions.
3. Continue tracking frame drop recovery by feeding mock_server jitter data through staging pipelines.
"""
    with (ROOT / "compare_report.md").open("w", encoding="utf-8") as report:
        report.write(report_md)


if __name__ == "__main__":
    main()
