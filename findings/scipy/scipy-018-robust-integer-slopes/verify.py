"""Check robust slopes against Python integers, Fractions and Sen's rank limits."""
from collections import Counter
from fractions import Fraction
from itertools import combinations, product
from math import isclose, sqrt
from random import Random
from statistics import NormalDist, median
import warnings

import numpy as np
from scipy import stats


def references(x, y, alpha=0.95):
    rows = [[] for _ in x]
    slopes = []
    for i, j in combinations(range(len(x)), 2):
        if x[i] != x[j]:
            slope = Fraction(y[j]-y[i], x[j]-x[i])
            rows[i].append(slope)
            rows[j].append(slope)
            slopes.append(slope)
    slopes.sort()
    def tie_term(arr):
        return sum(k*(k-1)*(2*k+5) for k in Counter(arr).values())
    n = len(y)
    variance = (n*(n-1)*(2*n+5) - tie_term(x) - tie_term(y)) / 18
    z = NormalDist().inv_cdf(min(alpha, 1-alpha)/2)
    distance = z * sqrt(max(0, variance))
    low = max(0, round((len(slopes)+distance)/2)-1)
    high = min(len(slopes)-1, round((len(slopes)-distance)/2))
    return median(slopes), slopes[low], slopes[high], median(map(median, rows))


def check_sample(x, y, dtype, alpha):
    expected = references(x, y, alpha)
    xx, yy = np.array(x, dtype=dtype), np.array(y, dtype=dtype)
    t = stats.theilslopes(yy, xx, alpha=alpha)
    s = stats.siegelslopes(yy, xx)
    for a, b in zip((t.slope, t.low_slope, t.high_slope, s.slope), expected):
        assert isclose(a, float(b), rel_tol=5e-15, abs_tol=0), (x, y, a, b)
    return 4


def rounded_integer(n, precision):
    # Round the exact magnitude to a p-bit binary significand, ties to even.
    k = max(abs(n).bit_length()-precision, 0)
    q, r = divmod(abs(n), 1 << k)
    if 2*r > 1 << k or (2*r == 1 << k and q % 2):
        q += 1
    return float((-1 if n < 0 else 1) * (q << k))


if __name__ == "__main__":
    rng = Random(25112026)
    checks = 0
    for dtype in (np.int64, np.uint64):
        low, high = np.iinfo(dtype).min, np.iinfo(dtype).max
        origins = [low, 2**53, 2**60, high-100]
        for origin, alpha in product(origins, (0.8, 0.95, 0.99)):
            for _ in range(6):
                x = [origin+k for k in (0, 1, 1, 3, 7, 15, 33)]
                y = [origin+rng.randrange(50) for _ in x]
                order = rng.sample(range(len(x)), len(x))
                checks += check_sample([x[i] for i in order], [y[i] for i in order],
                                       dtype, alpha)
            x = [low, low+1, low+2, high-3, high-1, high]
            y = [origin+k for k in (0, 3, 1, 5, 4, 2)]
            checks += check_sample(x, y, dtype, alpha)
    print(checks, "public slope and confidence limits matched rational references")

    from scipy.stats._stats_mstats_common import _slope_differences
    n_checks = 0
    for itype, ftype in product((np.int64, np.uint64), (np.float32, np.float64)):
        info = np.iinfo(itype)
        xx = sorted({v for k in (0, 23, 24, 31, 32, 52, 53, 54, 60, 62, 63, 64)
                     for q in (-1, 1) for d in (-2049, -1025, -3, -1, 0, 1, 3, 1025, 2049)
                     if info.min <= (v := q * (1 << k) + d) <= info.max}
                    | {info.min, info.max} | {rng.randint(info.min, info.max) for _ in range(50)})
        p = np.finfo(ftype).nmant + 1
        result = _slope_differences(np.array(xx, dtype=itype), np.dtype(ftype), np)
        expected = np.array([[rounded_integer(i-j, p) for j in xx] for i in xx], dtype=ftype)
        np.testing.assert_array_equal(result, expected)
        n_checks += result.size
    print(n_checks, "pairwise differences matched independently rounded integer gaps")

    x = np.arange(5, dtype=np.int64) + 2**60
    y = np.array([[0., .5, np.nan, 1.5, 2.], [0., -2., -4., -6., -8.]])
    for f in (stats.theilslopes, stats.siegelslopes):
        for method in (('separate', 'joint') if f is stats.theilslopes
                       else ('separate', 'hierarchical')):
            omit = f(y, x, axis=1, method=method, keepdims=True, nan_policy='omit')
            np.testing.assert_array_equal(omit.slope, [[.5], [-2.]])
            propagate = f(y, x, axis=1, method=method, nan_policy='propagate')
            assert np.isnan(propagate.slope[0]) and propagate.slope[1] == -2.
            try:
                f(y, x, axis=1, method=method, nan_policy='raise')
            except ValueError as exc:
                assert 'nan' in str(exc).lower()
            else:
                raise AssertionError("nan_policy='raise' accepted a NaN")
            mx = np.ma.array(x, mask=[False, True, False, False, False])
            with warnings.catch_warnings():
                warnings.simplefilter('ignore', DeprecationWarning)
                masked = f(y, mx, axis=1, method=method, nan_policy='omit')
            np.testing.assert_array_equal(masked.slope, [.5, -2.])
    print("Mixed dtypes, masks, broadcasting, both intercept methods, nan_policy and keepdims checked")

    # Two influential points are masked. Keeping them would give slopes -65.5
    # and -198.5 instead of 1 for the Theil and Siegel fits, respectively.
    bad = np.array([0., 400., 2., -500., 4.])
    mask = np.array([False, True, False, True, False])
    with warnings.catch_warnings():
        warnings.simplefilter('ignore', DeprecationWarning)
        for masked_fun, fun in ((stats.mstats.theilslopes, stats.theilslopes),
                                (stats.mstats.siegelslopes, stats.siegelslopes)):
            assert masked_fun(bad, np.ma.array(x, mask=mask)).slope == 1.
            for z in (bad, np.stack((bad, 2*bad))):
                out = fun(z, np.ma.array(x, mask=mask), axis=-1)
                np.testing.assert_array_equal(out.slope, 1. if z.ndim == 1 else [1., 2.])
    print("Masked influential observations were excluded in the public and legacy APIs")
