"""Compare public robust-regression results with medians of exact rational numbers."""
from fractions import Fraction
from itertools import combinations
from math import isclose
from random import Random
from statistics import median
import warnings

import numpy as np
from reproduce import METHODS


def references(xs, ys):
    x, y = ([Fraction(v) for v in np.asarray(a).tolist()] for a in (xs, ys))
    pairs = []
    slopes = [[] for _ in x]
    intercepts = [[] for _ in x]
    for i, j in combinations(range(len(x)), 2):
        if x[i] == x[j]:
            continue
        slope = (y[j]-y[i]) / (x[j]-x[i])
        intercept = y[i]-slope*x[i]
        pairs.append(slope)
        for k in (i, j):
            slopes[k].append(slope)
            intercepts[k].append(intercept)
    theil = median(pairs)
    siegel = median(list(map(median, slopes)))
    return (median(y) - theil*median(x), median([v-theil*u for u, v in zip(x, y)]),
            median(list(map(median, intercepts))), median([v-siegel*u for u, v in zip(x, y)]))


def samples():
    rng = Random(3075)
    n = 10**18
    for start_x, start_y, dtype in ((n, n, 'int64'), (2**64-400, 2**64-400, 'uint64'),
                                    (-n, -n, 'int64'), (-n, n, 'int64')):
        for _ in range(24):
            x = [start_x+rng.randrange(70) for _ in range(8)]
            sign = 1 if start_x*start_y > 0 else -1
            y = [start_y+(u-start_x)*sign+rng.randrange(-12, 13) for u in x]
            yield np.array(x, dtype=dtype), np.array(y, dtype=dtype)
    for _ in range(48):
        x = np.array([rng.randint(-n, n) for _ in range(8)])
        yield x, x + [rng.randrange(-5, 6) for u in x]
    for _ in range(15):
        x = np.array([128*(n//128+rng.randrange(80)) for _ in range(7)])
        y = x + [rng.randrange(-80, 81) for u in x]
        yield x.astype(float), y
        yield x, y.astype(float)
    fib = [0, 1]
    while fib[-1] < n:
        fib.append(sum(fib[-2:]))
    for width in range(2, 9):
        for end in range(1, 9):
            x, y = fib[-width-end:-end], fib[-width-end-1:-end-1]
            for order in (range(width), rng.sample(range(width), width)):
                yield np.asarray(x)[order], np.asarray(y)[order]
    x = n + np.arange(4)
    yield x, np.arange(4)*np.nextafter(0., 1.)
    yield x, np.asarray([1000., 1002., 1004., 1006.], dtype=np.float16)
    yield x, np.linspace(1., 1.00000000000001, 4)*1e295
    yield np.array([1., 2., 3., 4.])*1e-290, x+[0, 3, 5, 6]
    yield np.array([2**64-i for i in (5, 6, 8, 9)], dtype=np.uint64), [.123, -.411, .749, 1.]
    yield n+3*np.arange(4), n//3+2+np.arange(4)
    yield [n, n+128, n+128, n+512, n+768], [n+1, n+129, n+129, n+513, n+769]


def check_arrays():
    count = 0
    max_error = 0.
    for x, y in samples():
        for (estimator, method), exact in zip(METHODS, references(x, y)):
            actual = float(estimator(y, x, method=method).intercept)
            expected = float(exact)
            assert isclose(actual, expected, rel_tol=3e-13, abs_tol=0.), (
                estimator.__name__, method, x, y, actual, exact)
            if expected:
                max_error = max(max_error, abs((actual-expected)/expected))
            count += 1
    print(f"{count} intercepts on {count//4} samples matched the rational reference.")
    print(f"Maximum relative error on nonzero references {max_error:.3g}; zeros checked exactly.")


def check_axes_masks():
    import array_api_strict as strict
    import marray

    n = 10**18
    x = n+np.array([5, 5, 23, 66, 114, 293, 382])
    y = x+np.array([3, 8, 18, -10000, -2, 8, 66])
    xm = np.array([0, 1, 0, 0, 0, 0, 0], dtype=bool)
    ym = np.array([0, 0, 0, 1, 0, 0, 0], dtype=bool)
    valid = ~(xm | ym)
    for backend in (np, strict):
        ns = marray.masked_namespace(backend)
        mx = ns.asarray(np.stack([x, x, x]), mask=np.stack([xm, xm, np.ones_like(xm)]))
        my = ns.asarray(np.stack([y, y, y]), mask=np.stack([ym, np.ones_like(ym), ym]))
        for (estimator, method), expected in zip(METHODS, references(x[valid], y[valid])):
            result = estimator(my, mx, axis=-1, keepdims=True, method=method).intercept
            np.testing.assert_array_equal(np.asarray(result.mask), [[False], [True], [True]])
            assert isclose(float(result.data[0, 0]), float(expected), rel_tol=3e-13)
    x = n + 128*np.arange(4)
    y = np.array([x.astype(float), [0., np.inf, 20., 30.], [3., np.nan, 7., 22.]])
    for estimator, method in METHODS:
        result = estimator(y, x, method=method, axis=-1, nan_policy='omit').intercept
        single = [estimator(row, x, method=method, nan_policy='omit').intercept for row in y]
        np.testing.assert_allclose(result, single, rtol=3e-13, atol=0., equal_nan=True)
    print("Masked outliers, all-masked rows and keepdims passed on NumPy and array-api-strict.")
    print("Mixed finite, infinite and NaN rows matched individual calls for all four methods.")


if __name__ == "__main__":
    check_arrays()
    with warnings.catch_warnings():
        warnings.simplefilter("ignore", RuntimeWarning)
        check_axes_masks()
