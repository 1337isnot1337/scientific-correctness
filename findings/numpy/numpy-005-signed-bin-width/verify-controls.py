from bisect import bisect_right
from fractions import Fraction
from itertools import pairwise, product

import numpy as np


def exact_bins(samples, edges, weights):
    """Exact bin masses and widths using Python integers and rational arithmetic."""
    masses = [0] * (len(edges) - 1)
    for value, weight in zip(samples, weights):
        if edges[0] <= value <= edges[-1]:
            i = min(bisect_right(edges, value) - 1, len(masses) - 1)
            masses[i] += weight
    total = sum(masses)
    return [Fraction(m, total * (b - a)) for m, a, b in zip(masses, edges, edges[1:])]


if __name__ == "__main__":
    comparisons = 0
    for order, kind, size in product(["<", ">"], ["i", "u"], [1, 2, 4, 8]):
        dt = np.dtype(f"{order}{kind}{size}")
        low, high = np.iinfo(dt).min, np.iinfo(dt).max
        for interior in (
            [low + 1, high - 2],
            [low + 2, low + 3],
            [high - 3, high - 1],
            [(low + high) // 2],
        ):
            bounds = [low, *interior, high]
            data = [*bounds, low, high, high - 1]
            for freq in ([1] * len(data), list(range(1, len(data) + 1))):
                exact = exact_bins(data, bounds, freq)
                edges = np.array(bounds, dtype=dt)
                obs = np.array(data, dtype=dt)
                for many in (False, True):
                    if many:
                        hist, returned = np.histogramdd(
                            obs[:, None], bins=(edges,), density=True, weights=freq
                        )
                        returned = returned[0]
                    else:
                        hist, returned = np.histogram(
                            obs, bins=edges, density=True, weights=freq
                        )
                    np.testing.assert_array_equal(returned, edges, strict=True)
                    np.testing.assert_allclose(
                        hist, list(map(float, exact)), rtol=2e-15, atol=0
                    )
                    widths = [b - a for a, b in pairwise(bounds)]
                    np.testing.assert_allclose(
                        sum(f * v for f, v in zip(widths, hist)), 1.0
                    )
                    comparisons += len(exact)
    print(comparisons, "individual bin comparisons against rational densities")
    x = np.array([-100, 0, 100], dtype=np.int8)
    edges = np.array([-100, 100], dtype=np.int8)
    for d in (1, 2, 3, 4):
        samples = np.tile(x[:, None], d)
        density, _ = np.histogramdd(samples, bins=[edges] * d, density=True)
        np.testing.assert_allclose(
            density.item(), float(Fraction(1, 200**d)), rtol=2e-15, atol=0
        )
    print("one through four wide axes: passed")
    for dtype in (np.float16, np.float32, np.float64, object):
        edges = np.array([0, 3, 4], dtype=dtype)
        hist, _ = np.histogram(edges, bins=edges, density=True)
        np.testing.assert_allclose(hist, [1 / 9, 2 / 3])
    print("floating-point and object bin edges: passed")
