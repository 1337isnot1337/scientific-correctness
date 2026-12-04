"""Use exact rational arithmetic to solve the expectile on each candidate interval."""
from fractions import Fraction
from itertools import product

import numpy as np
from scipy.stats import expectile


def exact(values, weights, alpha):
    points = sorted((Fraction(float(v)), Fraction(float(w)))
                    for v, w in zip(values, weights) if w > 0)
    if alpha in (0, 1):
        return points[0 if alpha == 0 else -1][0]
    for split in range(1, len(points)+1):
        factors = [w * (1-alpha if i < split else alpha)
                   for i, (_, w) in enumerate(points)]
        t = sum(f*v for f, (v, _) in zip(factors, points)) / sum(factors)
        if points[split-1][0] <= t <= points[min(split, len(points)-1)][0]:
            return t
    raise AssertionError("The balance equation must have a root in the sample range.")


checks = 0
for dtype, exponents, translated in [
    (np.float32, [-140, -120, -50, 0, 60, 120], 2.**26),
    (np.float64, [-1060, -1018, -500, 0, 500, 1000], 2.**48),
]:
    shapes = [[-3, -1, 1, 4], [-4, -4, -1, 0], [0, 1, 1, 4], [1, 2, 4, 4]]
    rows = [np.array(shape, dtype=dtype)*dtype(2.**exp)
            for shape, exp in product(shapes, exponents)]
    for origin in [-translated, translated]:
        rows.extend(dtype(origin) + np.array(shape, dtype=dtype)*np.spacing(dtype(translated))
                    for shape in shapes)
    rows.extend([np.zeros(4, dtype=dtype), np.full(4, translated, dtype=dtype)])
    rows = np.array(rows)
    u = Fraction(float(np.finfo(dtype).eps))
    tiny = Fraction(float(np.nextafter(dtype(0), dtype(1))))
    worst = Fraction()
    for weight_row in ([1, 1, 1, 1], [3, 1, 2, 4]):
        w = np.broadcast_to(np.array(weight_row, dtype=dtype), rows.shape)
        for alpha in (Fraction(0), Fraction(1, 8), Fraction(1, 4), Fraction(1, 2),
                      Fraction(3, 4), Fraction(7, 8), Fraction(1)):
            with np.errstate(over="raise", invalid="raise"):
                result = expectile(rows, float(alpha), weights=w, axis=1, keepdims=True)
            assert result.shape == (len(rows), 1) and result.dtype == dtype
            for data, measured in zip(rows, result[:, 0]):
                expected = exact(data, weight_row, alpha)
                error = abs(Fraction(float(measured)) - expected)
                width = Fraction(float(data.max())) - Fraction(float(data.min()))
                ulp = abs(Fraction(float(np.spacing(dtype(float(expected))))))
                # Account for rounding the answer back to the input coordinates.
                bound = ulp + 8*u*width + tiny
                assert error <= bound, (dtype, data, weight_row, alpha, measured, float(expected))
                if width:
                    worst = max(worst, max(Fraction(), error-ulp-tiny)/width)
                checks += 1
    print(dtype.__name__, "largest error beyond one output ULP and a subnormal step,",
          "as a fraction of sample width:", float(worst))
print(checks, "weighted, batched results matched piecewise rational references within the stated bounds.")

a = np.array([[0., np.nan, 4.], [1., 2., 3.]])
expected = [float(exact([0, 4], [1, 1], Fraction(1, 4))),
            float(exact([1, 2, 3], [1]*3, Fraction(1, 4)))]
np.testing.assert_allclose(expectile(a, .25, axis=1, nan_policy="omit"), expected)
np.testing.assert_allclose(expectile(a, .25, axis=1), [np.nan, expected[1]])
for alpha in (.25, .5, .75):
    data = np.array([1e9, 1e9+128, 1e9+256], dtype=np.float32)
    weights = np.array([2, 3, 1], dtype=np.float32)
    assert expectile(data, alpha, weights=weights) == expectile(np.repeat(data, weights.astype(int)), alpha)
print("NaN handling and integer-weight replication controls passed.")
