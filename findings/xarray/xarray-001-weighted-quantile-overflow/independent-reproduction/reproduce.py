import warnings

import numpy as np
import xarray as xr


values = xr.DataArray([0.0, 10.0, 20.0], dims="x")
q = [0.25, 0.75]
expected = np.quantile(values, q).tolist()
print(f"xarray {xr.__version__}")
for scale, dtype in [(1, "uint8"), (100, "uint8"), (1e155, "float64"), (1e-170, "float64")]:
    weights = xr.DataArray(np.full(3, scale, dtype=dtype), dims="x")
    with warnings.catch_warnings(record=True) as caught:
        warnings.simplefilter("always", RuntimeWarning)
        actual = values.weighted(weights).quantile(q).values.tolist()
    print(f"{scale=} {dtype=}: actual={actual}, expected={expected}")
    for warning in caught:
        print(f"  {warning.category.__name__}: {warning.message}")
