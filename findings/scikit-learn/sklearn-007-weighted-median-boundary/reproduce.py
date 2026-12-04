"""Compare weighted regression metrics and quantiles with exact mass on two points."""
from fractions import Fraction
import platform

import numpy as np
import scipy
import sklearn
from sklearn.metrics import d2_absolute_error_score, median_absolute_error
from sklearn.preprocessing import QuantileTransformer


def reference(w0, w1, q):
    if q == 0:
        return 0
    if q == 1:
        return 8
    target = q * (w0 + w1)
    if w0 == target:
        return 4
    return 0 if w0 > target else 8


print(f"scikit-learn {sklearn.__version__}, NumPy {np.__version__}, SciPy {scipy.__version__}, Python {platform.python_version()}")
for label, dtype, weights in [
    ("integer ratio", np.float64, [3, 1]),
    ("same ratio scaled", np.float64, [3 * 2.**-54, 2.**-54]),
    ("normalized strict majority", np.float32, [.5 + 2.**-24, .5 - 2.**-24]),
    ("exact tie", np.float64, [2.**-54, 2.**-54]),
]:
    w = np.array(weights, dtype=dtype)
    x = np.array([0, 8], dtype=dtype)
    zeros = np.zeros_like(x)
    a, b = map(lambda value: Fraction(float(value)), w)
    expected = [reference(a, b, Fraction(i, 4)) for i in range(5)]
    median = expected[2]
    null_loss = a * abs(median) + b * abs(8 - median)
    expected_score = 1 - 8 * b / null_loss
    print(label, "relative weights", [str(a / (a + b)), str(b / (a + b))])
    print("median absolute error", median_absolute_error(zeros, x, sample_weight=w),
          "exact", median)
    print("D2 for constant zero", d2_absolute_error_score(x, zeros, sample_weight=w),
          "exact", float(expected_score))
    transformer = QuantileTransformer(n_quantiles=5, subsample=None)
    transformer.fit(x[:, None], sample_weight=w)
    print("quantile grid", transformer.quantiles_[:, 0].tolist(), "exact", expected)
