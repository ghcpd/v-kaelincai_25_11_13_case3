def smooth_sequence(start, end, steps=6):
    # simple progressive interpolation that converges to target
    seq = []
    cur = start
    for i in range(steps):
        cur = cur + (end - cur) * 0.5
        seq.append(cur)
    return seq


def smoothness_score(seq):
    # higher is smoother: 1 - normalized average delta
    if len(seq) < 2: return 1.0
    deltas = [abs(seq[i] - seq[i-1]) for i in range(1, len(seq))]
    avg = sum(deltas) / len(deltas)
    return max(0.0, min(1.0, 1.0 - (avg/40.0)))
