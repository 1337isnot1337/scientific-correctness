import warnings
from fractions import Fraction

import numpy as np
import xarray as xr


data = xr.DataArray([1, 3], dims="x")
print(f"xarray {xr.__version__}, NumPy {np.__version__}")
for values, dtype, expected in [
    ([12, 20], "uint8", Fraction(42, 17)),
    ([12, 20], "int64", Fraction(42, 17)),
    ([16, 16], "uint8", Fraction(2)),
    ([2**63, 2**63], "uint64", Fraction(2)),
    ([1e-200, 1e-200], "float64", Fraction(2)),
    ([1e308, 1e308], "float64", Fraction(2)),
]:
    weights = xr.DataArray(np.array(values, dtype=dtype), dims="x")
    with warnings.catch_warnings(record=True) as captured:
        warnings.simplefilter("always")
        actual = data.weighted(weights).quantile(0.5).item()
    print(f"{dtype} {values}: {actual}, expected {float(expected)}")
    for warning in captured:
        print(f"  {warning.category.__name__}: {warning.message}")
