from fractions import Fraction as F
import itertools
import math
import warnings

import numpy as np
from scipy.spatial import distance as dist


def exact(u, v, weights):
    total = F()
    for x, y, weight in zip(u, v, weights):
        a, b, w = (F(*np.float64(t).as_integer_ratio()) for t in (x, y, weight))
        den = abs(a) + abs(b)
        if den:
            total += abs(a - b) * w / den
    try:
        return float(total)
    except OverflowError:
        return math.inf


def check(label, actual, expected, tolerance=3):
    a, b = np.broadcast_arrays(
        np.asarray(actual, dtype=float), np.asarray(expected, dtype=float)
    )
    infinite_bad = np.isinf(a) != np.isinf(b)
    finite = np.isfinite(a) & np.isfinite(b)
    ua, ub = a[finite].view("u8"), b[finite].view("u8")
    err = np.maximum(ua, ub) - np.minimum(ua, ub)
    nf = np.count_nonzero(infinite_bad | np.isnan(a) | (a < 0))
    far = np.count_nonzero(err > tolerance)
    print(
        f"{label:<27s} n={a.size:<5d} wrong_nonfinite={nf:<4d} outside_{tolerance}ULP={far:<4d} max_ULP={err.max(initial=0)}"
    )
    return nf + far


def samples():
    rng = np.random.default_rng(42764)
    smallest = np.nextafter(0.0, 1.0)
    maximum = float(np.finfo(float).max)
    edge = [
        0.0,
        -0.0,
        smallest,
        2 * smallest,
        7 * smallest,
        np.finfo(float).tiny,
        2.0**-1000,
        0.25,
        2.0,
        2.0**960,
        2.0**1022,
        3.0 * 2.0**1022,
        np.nextafter(maximum, 0.0),
        maximum,
    ]
    pairs = list(itertools.product(edge, edge))
    pairs += [(x, -y) for x, y in pairs] + [(-x, -y) for x, y in pairs]
    exponents = rng.integers(-1074, 1024, (1500, 2))
    signs = rng.choice([-1.0, 1.0], (1500, 2))
    for exp, sign in zip(exponents, signs):
        x, y = np.ldexp(rng.uniform(1.0, 2.0, 2), exp) * sign
        pairs.extend([(x, y), (x, np.nextafter(x, 0.0))])
    uv = np.asarray(pairs)
    weights = np.array(
        [
            smallest,
            2 * smallest,
            np.finfo(float).tiny,
            2.0**-512,
            0.125,
            1.0,
            13.0,
            2.0**800,
            maximum,
            0.0,
        ]
    )
    return uv, np.resize(weights, len(pairs))


def matrix_cases():
    s = np.nextafter(0.0, 1.0)
    h = np.finfo(float).max
    X = np.array(
        [
            [h, 7 * s, 3.0, 0.0],
            [np.nextafter(h, 0.0), 3 * s, -2.0, 0.0],
            [-h, -5 * s, 9.0, -0.0],
            [3 * 2.0**1022, 0.0, 0.0, 1.0],
            [2.0**1023, -0.0, 0.0, 1.0],
        ]
    )
    W = [
        [1.0, 0.5, 2.0, 3.0],
        [0.0, s, 0.0, 0.0],
        [1.0, 0.0, 0.0, 0.0],
        [0.0, 2.0**-300, 0.0, 0.0],
        [2.0**900, s, 1e-300, 0.5],
        [h, s, 0.0, 0.0],
        None,
    ]
    errors = 0
    for metric in ("canberra", dist.canberra, "test_canberra"):
        row, col, expected_p, expected_c = [], [], [], []
        for w in W:
            weights = np.ones(X.shape[1]) if w is None else np.asarray(w)
            expected_p.extend(
                exact(i, j, weights) for i, j in itertools.combinations(X, 2)
            )
            expected_c.extend(
                exact(i, j, weights) for i, j in itertools.product(X[::-1], X)
            )
            kwargs = {} if w is None else {"w": w}
            out_p = np.empty(10)
            out_c = np.empty((5, 5))
            assert dist.pdist(X, metric=metric, out=out_p, **kwargs) is out_p
            assert dist.cdist(X[::-1], X, metric=metric, out=out_c, **kwargs) is out_c
            row.extend(out_p)
            col.extend(out_c.flat)
        name = metric if isinstance(metric, str) else "callable"
        errors += check("pdist " + name, row, expected_p)
        errors += check("cdist " + name, col, expected_c)
    return errors


def main():
    uv, w = samples()
    x, y = uv[:, 0, None], uv[:, 1, None]
    errors = 0
    for weights in [None, w[:, None]]:
        unit = np.ones_like(x) if weights is None else weights
        e = [exact(a, b, v) for a, b, v in zip(x, y, unit)]
        d = dist.canberra(x, y, w=weights)
        errors += check("batched " + ("unit" if weights is None else "weighted"), d, e)
        if weights is None:
            errors += check("batched reverse", dist.canberra(y, x), e)
    errors += matrix_cases()
    return errors


if __name__ == "__main__":
    with np.errstate(all="ignore"), warnings.catch_warnings():
        warnings.simplefilter("ignore", RuntimeWarning)
        raise SystemExit(bool(main()))
