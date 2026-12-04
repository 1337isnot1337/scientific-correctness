from fractions import Fraction
import warnings

import numpy as np
import sklearn
from sklearn.metrics import class_likelihood_ratios


y_true = [0, 0, 1, 1]
y_pred = [0, 1, 0, 1]
weights = np.array([3, 1, 2, 6], dtype=np.int64)

print("scikit-learn", sklearn.__version__)
for scale in (1, 10**9):
    with warnings.catch_warnings(record=True) as caught:
        warnings.simplefilter("always")
        ratios = class_likelihood_ratios(y_true, y_pred, sample_weight=weights * scale)
    print(f"scale={scale}, ratios={ratios}")
    for warning in caught:
        print(f"{warning.category.__name__}: {warning.message}")

tpr, fpr = Fraction(6, 8), Fraction(1, 4)
print(f"exact LR+ and LR-: {tpr / fpr}, {(1 - tpr) / (1 - fpr)}")
