import numpy as np
import xarray as xr


data = xr.DataArray(
    [[1, 2, np.nan, np.nan], [1, 2, 3, np.nan], [1, 2, 3, 4]],
    dims=("site", "time"),
)
ddof = 3

reference = np.ma.cov(np.ma.masked_invalid(data.values), ddof=ddof)
print("xarray", xr.__version__)
print("valid observations:", data.count("time").values)
print("xr.cov:", xr.cov(data, data, dim="time", ddof=ddof).values)
print("masked NumPy covariance diagonal:", reference.diagonal())
