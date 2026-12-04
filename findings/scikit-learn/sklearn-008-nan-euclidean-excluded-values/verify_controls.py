from math import sqrt

import numpy as np
from sklearn.metrics.pairwise import nan_euclidean_distances


rng = np.random.default_rng(71)
checked = 0
for dtype, extreme in ((np.float32, 1e20), (np.float64, 1e155)):
    for sentinel in (np.nan, -100):
        for excluded in (0, extreme):
            left = rng.integers(-10, 11, size=(9, 6)).astype(dtype)
            right = rng.integers(-10, 11, size=(12, 6)).astype(dtype)
            left_missing = rng.random(left.shape) < 0.3
            right_missing = rng.random(right.shape) < 0.3
            left_missing[:, -2:] = [False, True]
            right_missing[:, -2:] = [True, False]
            left_missing[0] = True
            right_missing[0] = True
            left[:, -2] = excluded
            right[:, -1] = excluded
            left[left_missing] = sentinel
            right[right_missing] = sentinel
            expected2 = np.full((len(left), len(right)), np.nan, dtype=dtype)
            for i, a in enumerate(left):
                for j, b in enumerate(right):
                    shared = ~(left_missing[i] | right_missing[j])
                    if shared.any():
                        total = sum((int(x) - int(y))**2 for x, y in zip(a[shared], b[shared]))
                        expected2[i, j] = len(a) * total / np.count_nonzero(shared)
            for squared, expected in ((True, expected2), (False, np.sqrt(expected2))):
                with np.errstate(over="raise", invalid="raise"):
                    actual = nan_euclidean_distances(
                        left, right, squared=squared, missing_values=sentinel
                    )
                np.testing.assert_allclose(actual, expected, rtol=5e-7, atol=0)
                checked += actual.size

with np.errstate(over="raise", invalid="raise"):
    large = nan_euclidean_distances([[1e200, 1e200]], [[0, np.nan]])[0, 0]
np.testing.assert_allclose(large, sqrt(2) * 1e200, rtol=1e-15)
print(f"{checked} distance comparisons against direct integer differences")
print(f"Unsquared distance with out-of-range square: {large:.16g}")
