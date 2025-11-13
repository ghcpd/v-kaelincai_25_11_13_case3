from src.animation import naive_move_sequence, is_jerky


def test_naive_is_jerky():
    seq = naive_move_sequence(10, 120, 6)
    assert is_jerky(seq)


def test_naive_not_jerky_when_small_deltas():
    seq = naive_move_sequence(10, 15, 6)
    # If threshold 20, small deltas are fine
    assert not is_jerky(seq, threshold=20)

if __name__ == '__main__':
    test_naive_is_jerky()
    test_naive_not_jerky_when_small_deltas()
    print('OK')
