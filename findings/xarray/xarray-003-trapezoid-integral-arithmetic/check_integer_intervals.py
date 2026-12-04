from fractions import Fraction
from itertools import product

import numpy as np
import xarray as xr

rng = np.random.default_rng(617)
int_types = (np.int8, np.uint8, np.int16, np.uint16, np.int64, np.uint64)
num_cases = 0
for coord_type, value_type in product(int_types, repeat=2):
    coord_range = np.iinfo(coord_type)
    value_range = np.iinfo(value_type)
    for _ in range(20):
        x = rng.integers(coord_range.min, coord_range.max, 2, dtype=coord_type, endpoint=True)
        y = rng.integers(value_range.min, value_range.max, 2, dtype=value_type, endpoint=True)
        width = int(x[1]) - int(x[0])
        height = int(y[1]) + int(y[0])
        expected = float(Fraction(width * height, 2))
        data = xr.DataArray(y, dims="x", coords={"x": x})
        np.testing.assert_allclose(data.integrate("x").item(), expected, rtol=5e-16, atol=0)
        np.testing.assert_allclose(
            data.cumulative_integrate("x").values, [0, expected], rtol=5e-16, atol=0
        )
        num_cases += 1
print(f"{num_cases} signed and unsigned integer cases matched exact rational trapezoids.")
