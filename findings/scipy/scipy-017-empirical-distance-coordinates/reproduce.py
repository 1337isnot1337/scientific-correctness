"""Compare public SciPy distances with the distances of point masses."""
import math
import platform

import numpy as np
import scipy
from scipy import stats


if __name__ == "__main__":
    print("SciPy", scipy.__version__, "NumPy", np.__version__, "Python", platform.python_version())
    epoch = 1_700_000_000_000_000_000
    for origin in (0, epoch, 2**63 - 1):
        a, b = [origin], [origin + 1]
        print("origin", origin)
        for f, reference in ((stats.wasserstein_distance, 1.0),
                             (stats.wasserstein_distance_nd, 1.0),
                             (stats.energy_distance, math.sqrt(2))):
            print(f"  {f.__name__}: {float(f(a, b))}  expected {reference}")
    u, v = [[epoch, 0]], [[epoch + 3, 4]]
    print("2D displacement (3, 4):", float(stats.wasserstein_distance_nd(u, v)),
          " expected", math.hypot(3, 4))
    u, v = [-epoch, epoch + 1], [-epoch, float(epoch)]
    print("half the mass moves one unit:", float(stats.wasserstein_distance(u, v)),
          " expected 0.5")
