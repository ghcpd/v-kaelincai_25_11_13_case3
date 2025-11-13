from tests.tests_post.utils import collect_metrics


def test_post_fade_visibility():
    metrics = collect_metrics()
    for entry in metrics:
        assert entry["fade_visibility"] >= 0.35, f"{entry['test_id']} fade visibility dropped ({entry['fade_visibility']})"
