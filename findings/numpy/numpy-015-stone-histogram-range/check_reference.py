"""Verify public histogram grids using rational scores and held-out densities."""

from fractions import Fraction
from math import ceil
import warnings

import numpy as np

from reproduce import choose, loss


def check(values, interval, *, integer=False):
    lo, hi = map(Fraction, interval)
    sample = [Fraction(x) for x in values if lo <= x <= hi]
    expected = choose(sample, lo, hi)
    if integer:
        expected = min(expected, ceil(hi - lo))
    dtype = int if integer else float
    x = np.array(values, dtype=dtype)
    with warnings.catch_warnings():
        warnings.simplefilter("ignore", RuntimeWarning)
        actual = len(np.histogram_bin_edges(x, bins="stone", range=interval)) - 1
        counts, edges = np.histogram(x, bins="stone", range=interval)
    if (
        np.sum(counts) != len(sample)
        or actual != len(counts)
        or (edges[0], edges[-1]) != interval
    ):
        raise AssertionError("The public edge and count outputs disagree")
    return actual == expected, actual, expected


def grid_cases():
    rng = np.random.default_rng(12731)
    for _ in range(48):
        # Use non-grid-aligned dyadic observations for exact, portable bin assignments.
        x = rng.integers(-100000, 100000, size=12).tolist()
        x = [v / 131072 for v in x]
        for bounds in [(-1, 1), (-3, 3), (-1, 0)]:
            yield x, bounds, False
    for x in ([], [0], [0, 0, 0], [-8, 0, 0, 8], [0, 0.25, 0.5, 0.75, 1]):
        yield x, (0, 2), False
    for x, bounds in [
        ([0, 1, 2, 3, 4], (0, 8)),
        ([0, 1] * 20, (0, 2)),
        ([0, 1, 2] * 7, (0, 3)),
        ([0, 2, 4, 6], (-1, 7)),
    ]:
        yield x, bounds, True


if __name__ == "__main__":
    failures = 0
    for number, (x, bounds, ints) in enumerate(grid_cases(), 1):
        match, actual, expected = check(x, bounds, integer=ints)
        if not match:
            failures += 1
            if failures <= 3:
                print(f"case {number} in {bounds}: got {actual}, expected {expected}")
    print(f"Seeded and boundary cases: {number - failures}/{number} matched")
    for n in (50, 500, 5000):
        # These are the two retained components from the upstream range test.
        x = np.hstack(
            [np.linspace(-10, -1, n // 5 * 2), np.linspace(1, 10, n // 5 * 3)]
        ).tolist()
        match, actual, expected = check(x, (-20, 20))
        failures += not match
        print(f"Upstream mixture n={n}: got {actual}, exact optimum {expected}")
    base = [Fraction(i, 4) for i in range(5)]
    for interval in [(0, 1), (0, 2), (-1, 3)]:
        lo, hi = map(Fraction, interval)
        costs = [loss(base, lo, hi, k) for k in range(1, 101)]
        winners = [k for k, v in enumerate(costs, 1) if v == min(costs)]
        print(
            f"Five-point example {interval}: all minimizing counts {winners}, minimum {min(costs)}"
        )
    raise SystemExit(bool(failures))
