import warnings

import dask
import dask.array as da
import numpy as np


print("Dask", dask.__version__)
np.set_printoptions(precision=17)
for values in ([[0.0, 3.0], [0.0, -3.0]], [[0j, 3 + 0j], [0j, 3j]]):
    samples = np.asarray(values)
    actual = da.corrcoef(da.from_array(samples, chunks=(1, 1)))
    print("Dask correlation matrix:", actual.compute())
    print("NumPy reference:", np.corrcoef(samples))
    with warnings.catch_warnings(record=True) as caught:
        warnings.simplefilter("always")
        angle = da.arccos(actual[0, 0].real).compute()
    print(f"angle from self-correlation: {angle}, expected 0")
    for warning in caught:
        print(f"{warning.category.__name__}: {warning.message}")
