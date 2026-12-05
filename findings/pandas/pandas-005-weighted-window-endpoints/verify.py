"""Compare weighted results with explicit inclusion inequalities and rational weights."""
from fractions import Fraction
from itertools import product
from math import isclose, isnan, nan, sqrt

import pandas as pd


def weights(kernel, n, periodic):
    if kernel == "boxcar" or n <= 1:
        return [Fraction(1)] * n
    length = n + int(periodic)
    half = (length + 1) // 2
    if length % 2:
        rising = [Fraction(k, half) for k in range(1, half + 1)]
        full = rising + rising[-2::-1]
    else:
        rising = [Fraction(2*k - 1, length) for k in range(1, half + 1)]
        full = rising + rising[::-1]
    return full[:n]


def reference(data, label, width, policy, center, min_periods, method, kernel, periodic):
    end = label + ((width - 1) // 2 if center or width == 0 else 0)
    start = end - width
    positions = [j for j in range(start, end + 1)
                 if (j > start or policy in ("both", "left"))
                 and (j < end or policy in ("both", "right"))]
    w = weights(kernel, len(positions), periodic)
    items = [(Fraction(data[i]), weight) for i, weight in zip(positions, w)
             if 0 <= i < len(data) and not isnan(data[i])]
    if len(items) < min_periods or not items:
        return 0. if not items and method == "sum" and min_periods == 0 else nan
    total = sum(a*b for a, b in items)
    mean = total / sum(b for _, b in items)
    if method == "sum":
        return float(total)
    if method == "mean":
        return float(mean)
    var = sum((a - mean)**2 * b for a, b in items) / sum(b for _, b in items)
    return float(var) if method == "var" else sqrt(var)


def equal(value, expected):
    return (isnan(value) and isnan(expected)) or isclose(value, expected, rel_tol=3e-13, abs_tol=2e-12)


if __name__ == "__main__":
    data = [1., 2., 100., -4., nan, 8., 16.]
    index = pd.Index(list("abcdefg"), name="measurement")
    s = pd.Series(data, index=index)
    checks = 0
    for width, center, policy, step in product((1, 2, 3, 4, 9), (False, True),
                                               ("right", "left", "both", "neither"), (1, 2, 3)):
        for minimum, (kernel, periodic) in product((None, 1), (("boxcar", False), ("triang", False), ("triang", True))):
            w = s.rolling(width, win_type=kernel, min_periods=minimum, closed=policy,
                          center=center, step=step)
            methods = ("sum", "mean", "var", "std") if kernel == "boxcar" else ("sum", "mean")
            for method in methods:
                args = {"ddof": 0} if method in ("var", "std") else {}
                answer = getattr(w, method)(sym=not periodic, **args)
                assert answer.index.equals(index[::step])
                for label, val in zip(range(0, len(data), step), answer):
                    expected = reference(data, label, width, policy, center,
                                         width if minimum is None else minimum, method, kernel, periodic)
                    assert equal(val, expected), (width, center, policy, minimum, kernel, periodic, method, label, val, expected)
                    checks += 1
    print(checks, "values checked against explicit window membership and rational weights")

    timed = pd.DataFrame({"time": pd.date_range("2025-01-01", periods=4),
                          "a": [1., 2., 100., 4.], "b": [3., 4., 20., 8.]})
    for policy in ("left", "both", "neither"):
        result = timed.rolling(2, win_type="boxcar", min_periods=1, closed=policy, on="time").sum()
        assert result.time.equals(timed.time)
        for col in ("a", "b"):
            for i, val in enumerate(result[col]):
                assert equal(val, reference(timed[col], i, 2, policy, False, 1, "sum", "boxcar", False))
    print("Three DataFrame endpoint policies preserved the on-column and matched both numeric columns")
    one = pd.Series([1., 3.]).rolling(1, win_type="boxcar", closed="neither", min_periods=0)
    assert one.sum().tolist() == [0., 0.] and one.mean().isna().all()
    print("Empty open intervals with min_periods=0 gave zero sums and undefined means")
