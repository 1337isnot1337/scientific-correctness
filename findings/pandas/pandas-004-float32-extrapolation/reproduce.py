"""Compare predictions with an exact line through the two observed points."""
from fractions import Fraction
import warnings

import numpy as np
import pandas as pd


def show(name, coords, values, target):
    for dtype in ("float32", "float64"):
        index = pd.Index(coords, dtype=dtype)
        points = [(Fraction(float(x)), Fraction(float(y)))
                  for x, y in zip(index, values) if not np.isnan(y)]
        (x0, y0), (x1, y1) = points
        x = Fraction(float(index[target]))
        expected = y0 + (y1 - y0) * (x - x0) / (x1 - x0)
        with warnings.catch_warnings(record=True) as seen:
            warnings.simplefilter("always")
            actual = pd.Series(values, index=index).interpolate(
                method="index", fill_value="extrapolate", limit_direction="both"
            ).iat[target]
        print(f"{name}, {dtype}: actual={float(actual)!r}, exact={expected}, "
              f"warnings={[str(w.message) for w in seen]}")


print(f"pandas {pd.__version__} ({pd.__git_version__}), NumPy {np.__version__}")
h = 2.**126
show("y = x - 1", [-1, 2**-24, 1], [-2, 2**-24 - 1, np.nan], 2)
show("right extrapolation", [-3*h, h, 2*h], [0, 4, np.nan], 2)
show("left extrapolation", [-3*h, 2*h, 3*h], [np.nan, 1, 2], 0)
