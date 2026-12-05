"""Time the public SciPy function on deterministic integer and floating samples."""
import statistics
from timeit import repeat

import numpy as np
import scipy
from scipy.stats import median_abs_deviation

rng = np.random.default_rng(23)
print("SciPy", scipy.__version__, "NumPy", np.__version__, "median microseconds per call")
for size, number in [(128, 120), (65536, 12)]:
    sample = rng.integers(0, 2000, size, dtype=np.int64)
    for label, values in [("int32", sample.astype(np.int32)), ("int64", sample),
                          ("timestamps", sample + 1_796_428_800_000_000_000),
                          ("float64", sample.astype(np.float64))]:
        samples = repeat(lambda: median_abs_deviation(values), repeat=7, number=number)
        print(size, label, f"{statistics.median(samples)/number*1e6:.2f}")
