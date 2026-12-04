import numpy as np
import scipy
from scipy import signal, stats

print("SciPy", scipy.__version__)
x = np.array([2**53, 2**53 + 1, 2**53], dtype=np.int64)
expected = [i for i in range(1, len(x) - 1) if x[i-1] < x[i] > x[i+1]]
print("find_peaks:", signal.find_peaks(x)[0].tolist(), "integer comparison:", expected)
print("gmean:", stats.gmean([0., 4.], weights=[0., 1.]), "after dropping zero weight:", stats.gmean([4.]))

