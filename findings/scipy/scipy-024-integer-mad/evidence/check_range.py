"""Check the full signed and unsigned integer ranges and small clusters."""

import random

import numpy as np
import scipy
from scipy.stats import median_abs_deviation as mad

from verify import reference


if __name__ == "__main__":
    rng = random.Random(1024)
    print("SciPy", scipy.__version__, scipy.version.git_revision)
    for dtype in (np.int8, np.uint8, np.int16, np.uint16, np.int32, np.uint32,
                  np.int64, np.uint64):
        info = np.iinfo(dtype)
        low, high = int(info.min), int(info.max)
        exact = within_ulp = severe = total = 0
        for n in range(1, 18):
            small = [rng.randrange(0, 32) for _ in range(n)]
            rows = [
                [low+i for i in small],
                [high-i for i in small],
                [low+i if j < n//2 else high-i for j,i in enumerate(small)],
                [low+i if j < max(1,n//3) else high-i for j,i in enumerate(small)],
                [rng.randrange(low, high+1) for _ in range(n)],
            ]
            for row in rows:
                rng.shuffle(row)
                x = np.asarray(row, dtype=dtype)
                observed, expected = mad(x), float(reference(row))
                exact += int(observed == expected)
                within_ulp += int(abs(observed - expected) <= np.spacing(expected))
                severe += int(abs(observed - expected) > max(1e-12*expected, 1e-20))
                total += 1
        print(f"{dtype.__name__}: {exact}/{total} correctly rounded, "
              f"{within_ulp}/{total} within one ULP, {severe} beyond 1e-12 relative")
