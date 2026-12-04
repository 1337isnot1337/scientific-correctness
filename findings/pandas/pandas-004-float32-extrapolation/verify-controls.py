"""Exercise public interpolation entry points on exact, power-of-two coordinates."""
from fractions import Fraction
from itertools import product
import warnings

import numpy as np
import pandas as pd


def reference(index, values, pos):
    (x0, y0), (x1, y1) = [
        (Fraction(float(x)), Fraction(float(y)))
        for x, y in zip(index, values) if not np.isnan(y)
    ]
    x = Fraction(float(index[pos]))
    return float(y0 + (y1 - y0) * (x - x0) / (x1 - x0))


checks = 0
with warnings.catch_warnings():
    warnings.simplefilter("error", RuntimeWarning)
    for exponent, x, reverse, dtype, method in product(
        [-149, -125, -20, 0, 20, 100, 126],
        [[-3, 1, 2], [-3, 2, 3]],
        [False, True], ["float32", "float64", "Float32"], ["index", "values"]
    ):
        y = [0., 4., np.nan] if x[1] == 1 else [np.nan, 1., 2.]
        idx = pd.Index([v * 2.**exponent for v in x], dtype=dtype)
        if reverse:
            idx, y = idx[::-1], y[::-1]
        pos = next(i for i, value in enumerate(y) if np.isnan(value))
        expected = reference(idx, y, pos)
        series = pd.Series(y, index=idx)
        kwargs = dict(method=method, fill_value="extrapolate", limit_direction="both")
        for actual in (series.interpolate(**kwargs).iat[pos],
                       series.to_frame().interpolate(**kwargs).iat[pos, 0]):
            assert actual == expected, (exponent, x, reverse, dtype, method, actual, expected)
            checks += 1
print(f"{checks} predictions equal the exact rational references.")
