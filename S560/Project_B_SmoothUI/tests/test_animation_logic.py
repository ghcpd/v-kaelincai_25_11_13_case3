from src.animation import smooth_sequence, smoothness_score


def test_smoothed_sequence_is_smooth():
    seq = smooth_sequence(10, 220, steps=7)
    assert smoothness_score(seq) > 0.6

if __name__ == '__main__':
    test_smoothed_sequence_is_smooth()
    print('OK')
