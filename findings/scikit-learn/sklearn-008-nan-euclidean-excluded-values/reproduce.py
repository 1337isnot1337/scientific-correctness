from fractions import Fraction
from math import sqrt

import numpy as np
import sklearn
from sklearn.impute import KNNImputer
from sklearn.metrics.pairwise import nan_euclidean_distances


def exact_squared_distance(left, right):
    shared = [(float(a), float(b)) for a, b in zip(left, right)
              if np.isfinite(a) and np.isfinite(b)]
    if not shared:
        return float("nan")
    squared = sum((Fraction(a) - Fraction(b))**2 for a, b in shared)
    return squared * Fraction(len(left), len(shared))


print(f"scikit-learn {sklearn.__version__}; NumPy {np.__version__}")
for dtype, large, extreme in [(np.float32, 1e4, 1e20), (np.float64, 1e8, 1e155)]:
    left = np.asarray([[1, 0], [1, large], [1, extreme]], dtype=dtype)
    right = np.asarray([[2, np.nan]], dtype=dtype)
    with np.errstate(over="ignore", invalid="ignore"):
        results = nan_euclidean_distances(left, right, squared=True).ravel()
    print(f"{np.dtype(dtype)} squared distances")
    for sample, actual in zip(left, results):
        print(f"  excluded={sample[1]:.6g}, observed={actual:g}, "
              f"reference={exact_squared_distance(sample, right[0])}")

query = np.asarray([[2, np.nan, np.nan]])
for excluded in (0, 1e10):
    donors = np.asarray([[4, excluded, 10], [1, np.nan, 20]])
    reference_squared = [exact_squared_distance(query[0], row) for row in donors]
    expected = donors[min(range(len(donors)), key=reference_squared.__getitem__), 2]
    actual = KNNImputer(n_neighbors=1).fit(donors).transform(query)[0, 2]
    print(f"KNN excluded={excluded:g}, reference distances="
          f"{[sqrt(d) for d in reference_squared]}, observed={actual:g}, "
          f"reference={expected:g}")
