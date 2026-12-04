"""Spearman correlation must preserve the order of integer timestamps."""
import numpy as np
import scipy
from scipy import stats

elapsed_ns = np.array([0, 64, 128, 256], dtype=np.int64)
timestamps = 1_700_000_000_000_000_000 + elapsed_ns
measurements = np.array([1.0, 2.0, 3.0, 4.0])
print(f"SciPy {scipy.__version__}")
print(f"Timestamp ranks: {stats.rankdata(timestamps)}")
print(f"Measurement ranks: {stats.rankdata(measurements)}")
print("Expected statistic for identical ranks: 1")
print(f"spearmanrho on integer epoch timestamps: {stats.spearmanrho(timestamps, measurements)}")
print(f"spearmanrho on integer time since first sample: {stats.spearmanrho(elapsed_ns, measurements)}")

# Two of the 4! permutations give a correlation with absolute value one.
method = stats.PermutationMethod(n_resamples=np.inf)
print(f"Expected exact two-sided p-value: {2 / 24}")
print(f"Exact Spearman test: {stats.spearmanrho(timestamps, measurements, method=method)}")
