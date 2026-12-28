import math

import numpy as np


def wilson(k, n, z=1.96):
    if not n:
        return (float("nan"),) * 2
    p, d = k / n, 1 + z * z / n
    mid, half = (p + z * z / (2 * n)) / d, z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return mid - half, mid + half


def mcnemar(b, c):
    """Exact two-sided test on the pairs that disagree."""
    n = b + c
    return min(1.0, 2 * sum(math.comb(n, i) for i in range(min(b, c) + 1)) / 2**n) if n else 1.0


def cluster_interval(diffs, facts, reps=5000, seed=7):
    """95% interval for the mean of `diffs`, resampling whole facts because their wordings are related."""
    rng = np.random.default_rng(seed)
    names = sorted(set(facts))
    groups = [np.array([d for d, f in zip(diffs, facts) if f == n], float) for n in names]
    sums, sizes = np.array([g.sum() for g in groups]), np.array([len(g) for g in groups])
    pick = rng.integers(0, len(names), (reps, len(names)))
    return tuple(np.percentile(sums[pick].sum(1) / sizes[pick].sum(1), [2.5, 97.5]))
