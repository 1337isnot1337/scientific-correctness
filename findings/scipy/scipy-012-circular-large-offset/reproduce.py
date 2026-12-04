import math

import numpy as np
import scipy
from scipy import stats
from scipy.version import git_revision

r = math.sqrt(0.5)
print(f"SciPy {scipy.__version__}, revision {git_revision}")
print(f"NumPy {np.__version__}")
print(f"{'low':>18} {'statistic':>12} {'expected':>19} {'actual':>19}")
for dtype, offsets in (
    (np.float64, (0, -2**52, 2**52, 2**52 + 1)),
    (np.float32, (0, 2**22)),
):
    print(dtype.__name__)
    for offset in offsets:
        low = dtype(offset)
        x = low + np.array([2.0, 4.0], dtype=dtype)
        bounds = {"low": low, "high": dtype(offset + 8)}
        for name, expected, actual in (
            ("mean - low", 3.0, stats.circmean(x, **bounds) - low),
            ("variance", 1 - r, stats.circvar(x, **bounds)),
            ("std", math.sqrt(-2 * math.log(r)) * 4 / math.pi,
             stats.circstd(x, **bounds)),
        ):
            print(f"{low:18.0f} {name:>12} {expected:19.16g} {actual:19.16g}")
