"""Median absolute deviation of timestamp readings, in nanoseconds."""
from fractions import Fraction
from statistics import median
import platform

import numpy as np
import scipy
from scipy.stats import median_abs_deviation

print("Python", platform.python_version(), "NumPy", np.__version__, "SciPy", scipy.__version__)
print("SciPy revision", scipy.version.git_revision)
epoch = 1_796_428_800_000_000_000  # 2026-12-05 00:00 UTC, in nanoseconds
for offsets in ([0, 1, 2], [0, 128, 129, 130]):
    exact = [Fraction(epoch + offset) for offset in offsets]
    center = median(exact)
    expected = median([abs(t - center) for t in exact])
    for dtype in (np.int64, np.uint64):
        readings = np.array([int(t) for t in exact], dtype=dtype)
        observed = median_abs_deviation(readings)
        print(dtype.__name__, "offsets", offsets, "actual", observed, "ns, expected", expected, "ns")
    print("Subtract epoch first:", median_abs_deviation(np.array(offsets)), "ns")
