from fractions import Fraction

import numpy as np
import xarray as xr

print(f"Xarray {xr.__version__}")
cases = [
    ("boolean indicator", [0, 1], [True, True]),
    ("constant int16 signal", [0, 1], np.array([20_000, 20_000], dtype="int16")),
    ("descending uint8 coordinates", np.array([8, 7], dtype="uint8"), [1, 1]),
    (
        "adjacent large uint64 coordinates",
        np.array([2**63 + 7, 2**63 + 6], dtype="uint64"),
        [1, 1],
    ),
    (
        "cancelling int64 sample values",
        [0, 1],
        np.array([-(2**63), 2**63 - 1], dtype="int64"),
    ),
]
for name, coord, values in cases:
    interval = int(coord[1]) - int(coord[0])
    expected = float(Fraction(interval * (int(values[0]) + int(values[1])), 2))
    data = xr.DataArray(values, dims="x", coords={"x": coord})
    actual = data.integrate("x").item()
    cumulative = data.cumulative_integrate("x").isel(x=-1).item()
    print(f"{name}: expected {expected:g}, actual {actual:g}, cumulative {cumulative:g}")
