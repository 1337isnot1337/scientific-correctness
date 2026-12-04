"""Independent exact transport and energy references for finite supports."""
from fractions import Fraction
from itertools import permutations
from math import fsum, hypot, inf, isclose, sqrt
from random import Random

import numpy as np
from scipy import stats


def number(x):
    return Fraction(int(x)) if isinstance(x, (int, np.integer)) else Fraction(float(x))


def distribution(xs, weights):
    weights = [number(w) for w in weights]
    total = sum(weights)
    return sorted((number(x), w / total) for x, w in zip(xs, weights) if w)


def transport(a, b):
    # In one dimension matched mass moves between ordered atoms.
    a, b = list(a), list(b)
    i = j = 0
    cost = 0
    while i < len(a) and j < len(b):
        x, p = a[i]
        y, q = b[j]
        move = min(p, q)
        cost += move * abs(x - y)
        a[i] = x, p - move
        b[j] = y, q - move
        i += (p == move)
        j += (q == move)
    return float(cost)


def mean_separation(a, b):
    return sum(p * q * abs(x - y) for x, p in a for y, q in b)


def check1(u, v, wu, wv):
    a, b = distribution(u, wu), distribution(v, wv)
    w = transport(a, b)
    energy = sqrt(2 * mean_separation(a, b) - mean_separation(a, a) - mean_separation(b, b))
    for fn, expected in [(stats.wasserstein_distance, w),
                         (stats.wasserstein_distance_nd, w),
                         (stats.energy_distance, energy)]:
        result = float(fn(u, v, wu, wv))
        assert isclose(result, expected, rel_tol=2e-14, abs_tol=1e-15), (fn.__name__, result, expected)
    return 3


def check_nd(u, v):
    # Equal-mass transport reaches its minimum at an assignment.
    def cost(a, b):
        return hypot(*(float(number(x) - number(y)) for x, y in zip(a, b)))

    expected = min(fsum(cost(x, y) for x, y in zip(u, ordered)) / len(u)
                   for ordered in permutations(v))
    result = stats.wasserstein_distance_nd(u, v)
    assert isclose(result, expected, rel_tol=1e-13, abs_tol=1e-14), (result, expected)
    return 1


if __name__ == '__main__':
    rng = Random(20261204)
    count_1d = count_nd = 0
    for epoch in (0, 2**53, 1_700_000_000_000_000_000, -2**60, 2**63, 2**64 - 64):
        for _ in range(8):
            u = [epoch + rng.randrange(16) for _ in range(5)]
            v = [epoch + rng.randrange(16) for _ in range(4)]
            wu, wv = [0, 1, 2, 3, 1], [2, 1, 0, 1]
            count_1d += check1(u, v, wu, wv) + check1(v, u, wv, wu)
            a = [[epoch + rng.randrange(8), rng.randrange(8)] for _ in range(3)]
            b = [[epoch + rng.randrange(8), rng.randrange(8)] for _ in range(3)]
            count_nd += check_nd(a, b)
    for a, b in [
        (np.array([2**63-1], dtype=np.int64), np.array([2**63], dtype=np.uint64)),
        ([2**60 + 1, -2**60], [float(2**60), -2**60]),
        ([2**60 + 1, 0.125], [float(2**60), 0.125]),
        (np.array([2**60 + 1, float(2**60)], dtype=object), [2**60]),
        ([2**60 + 1, float(2**60)], [2**60]),
        ([-2**63, 2**63-1], [0]),
        (np.array([-128, 127], dtype=np.int8), np.array([0], dtype=np.int8)),
        (np.array([0, 255], dtype=np.uint8), np.array([1], dtype=np.uint8)),
        ([2**60 + 1, -0.25], [float(2**60), 0.125]),
    ]:
        count_1d += check1(a, b, [1]*len(a), [1]*len(b))
    # The distance itself exceeds binary64 range. Keep the infinite result.
    assert stats.wasserstein_distance([-1.e308], [10**308]) == inf
    print('Unrepresentably large Wasserstein distance: infinity')
    print(f'{count_1d} one-dimensional comparisons with exact transport and energy references')
    print(f'{count_nd} multidimensional comparisons with enumerated optimal assignments')
