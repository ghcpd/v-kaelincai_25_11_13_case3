def naive_move_sequence(start_pos, target_pos, steps):
    # immediate step jumps (no interpolation) — return a list of positions
    # This function is replicating Project A behavior for unit tests
    seq = []
    for i in range(steps):
        # instant set to target at each step
        seq.append(target_pos if i % 2 == 0 else start_pos)
    return seq


def is_jerky(seq, threshold=20):
    # jerky if any step delta exceeds threshold
    for i in range(1, len(seq)):
        if abs(seq[i] - seq[i-1]) > threshold:
            return True
    return False
