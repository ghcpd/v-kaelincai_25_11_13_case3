from tests.tests_post.utils import collect_metrics, load_cases


def test_post_animation_score():
    metrics = collect_metrics()
    cases = {case["test_id"]: case for case in load_cases()}
    for entry in metrics:
        threshold = cases[entry["test_id"]]["thresholds"]["min_animation_score"]
        assert entry["animation_score"] >= threshold, f"{entry['test_id']} score dropped below {threshold}"
