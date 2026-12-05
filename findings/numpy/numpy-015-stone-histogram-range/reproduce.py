"""A Stone leave-one-out score evaluated without NumPy's histogram routines."""

from fractions import Fraction
from math import isqrt

import numpy as np


def loss(samples, lower, upper, bins):
    width = (upper - lower) / bins
    counts = [0] * bins
    for x in samples:
        index = min((x - lower) // width, bins - 1)
        counts[index] += 1
    n = len(samples)
    integral = sum(c * c for c in counts) / (n * n * width)
    leave_one_out = sum(c * (c - 1) for c in counts) / (n * (n - 1) * width)
    return integral - 2 * leave_one_out


def choose(samples, lower, upper, limit=None):
    lower, upper = Fraction(lower), Fraction(upper)
    samples = [Fraction(x) for x in samples if lower <= x <= upper]
    if not samples or min(samples) == max(samples):
        return 1
    if limit is None:
        limit = max(100, isqrt(len(samples)))
    return min(range(1, limit + 1), key=lambda bins: loss(samples, lower, upper, bins))


if __name__ == "__main__":
    samples = [Fraction(i, 4) for i in range(5)]
    x = [float(a) for a in samples]
    print("NumPy", np.__version__)
    for interval in [(0, 1), (0, 2), (-1, 3)]:
        lower, upper = map(Fraction, interval)
        observed = np.histogram_bin_edges(x, bins="stone", range=interval).size - 1
        winner = choose(samples, lower, upper)
        print(
            f"range={interval}, selected={observed}, optimum={winner}, "
            f"selected loss={loss(samples, lower, upper, observed)}, "
            f"optimal loss={loss(samples, lower, upper, winner)}"
        )
    rounded = [0.87, 0.13, 0.0, 0.98, 0.35, 0.09]
    b = choose(rounded, min(rounded), max(rounded))
    actual = np.histogram_bin_edges(rounded, bins="stone").size - 1
    print(
        f"inferred range [0, 0.98]: selected={actual}, optimum={b}, "
        f"span / (span / optimum) = {max(rounded) / (max(rounded) / b)!r}"
    )
    counts, edges = np.histogram(x, bins="stone", range=(0, 2))
    print("counts", counts.tolist(), "edges", edges.tolist())
