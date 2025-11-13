from tests.tests_post.utils import collect_metrics, load_cases


def test_post_overlap_threshold():
    metrics = collect_metrics()
    cases = {case["test_id"]: case for case in load_cases()}
    for entry in metrics:
        threshold = cases[entry["test_id"]]["thresholds"]["max_overlap_pct"]
        assert entry["overlap_pct"] <= threshold + 0.2, f"{entry['test_id']} overlap {entry['overlap_pct']}% exceeds {threshold}"
