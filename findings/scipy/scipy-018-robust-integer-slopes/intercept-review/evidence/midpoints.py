"""Exercise median midpoints on a small fixed grid of integer-coordinate samples."""
from itertools import product
from math import isclose
from pathlib import Path
import sys
import warnings

import numpy as np
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from verify import METHODS, references


def compare():
    for size in (3, 4):
        x = 10**18 + np.arange(size, dtype=np.int64)
        counts = np.zeros(len(METHODS), dtype=int)
        total = 0
        for offsets in product((-1, 0, 1), repeat=size):
            y = x + offsets
            expected = references(x, y)
            for i, (estimator, method) in enumerate(METHODS):
                actual = float(estimator(y, x, method=method).intercept)
                counts[i] += not isclose(actual, float(expected[i]), rel_tol=3e-13, abs_tol=0.)
            total += 1
        print(f"{size} observations, {total} data sets")
        for (estimator, method), misses in zip(METHODS, counts):
            print(f"{estimator.__name__} {method}: {misses} mismatches")
    x = 10**18 + np.arange(3, dtype=np.int64)
    for offsets in ([0, 1, 0], [1, 0, 1]):
        y = x + offsets
        print(f"Response offsets {offsets}")
        for (estimator, method), ref in zip(METHODS, references(x, y)):
            print(estimator.__name__, method, "expected", str(ref), "actual",
                  float(estimator(y, x, method=method).intercept))


if __name__ == "__main__":
    with warnings.catch_warnings():
        warnings.simplefilter("ignore", RuntimeWarning)
        warnings.simplefilter("ignore", UserWarning)
        compare()
