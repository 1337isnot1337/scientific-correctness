"""Show the artificial ties introduced when Chatterjee xi casts timestamps."""
import math

import numpy as np
import scipy
from scipy import stats

elapsed_ns = np.array([256, 128, 64, 0], dtype=np.int64)
timestamps = 2**60 + elapsed_ns
measurements = np.array([4, 3, 2, 1], dtype=np.int64)
n = measurements.size
# In timestamp order the measurement ranks are [1, 2, 3, 4].
expected = 1 - 3 * (n - 1) / (n**2 - 1)
expected_p = 2 / math.factorial(n)
method = stats.PermutationMethod(n_resamples=np.inf)

print(f"SciPy {scipy.__version__}")
print(f"Distinct integer timestamps: {np.unique(timestamps).size}")
print(f"Distinct float64 timestamps: {np.unique(timestamps.astype(np.float64)).size}")
print(f"Analytic reference: xi={expected:.16g}, exact p={expected_p:.16g}")
print(f"Epoch timestamps: {stats.chatterjeexi(timestamps, measurements, method=method)}")
print(f"Elapsed time: {stats.chatterjeexi(elapsed_ns, measurements, method=method)}")
