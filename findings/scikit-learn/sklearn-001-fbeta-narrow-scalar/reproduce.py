from fractions import Fraction
import warnings

import numpy as np
from sklearn import __version__
from sklearn.metrics import fbeta_score


print(f"scikit-learn {__version__}, NumPy {np.__version__}")
print("Type, beta, actual, exact rounded to float64, warnings")
for beta in (16, np.int8(16), np.int8(12), np.float16(300), 1e154, 1e200):
    beta_squared = Fraction(float(beta)) ** 2
    expected = float((2 + 2 * beta_squared) / (2 + 3 * beta_squared))
    with warnings.catch_warnings(record=True) as captured:
        warnings.simplefilter("always")
        try:
            actual = fbeta_score([1, 1, 1, 0], [1, 1, 0, 0], beta=beta)
        except OverflowError as error:
            actual = f"{type(error).__name__}: {error}"
    print(type(beta).__name__, beta, actual, expected, [str(w.message) for w in captured])

for beta, y_true, y_pred in [(1e-200, [1, 0], [0, 0]), (1e200, [0, 0], [1, 0])]:
    try:
        actual = fbeta_score(y_true, y_pred, beta=beta, zero_division=1.0)
    except OverflowError as error:
        actual = f"{type(error).__name__}: {error}"
    print(f"No true positives, beta={beta}, actual={actual}, expected=0.0")
