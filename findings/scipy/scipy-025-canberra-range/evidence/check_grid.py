"""Compare all pairs in signed grids at widely separated physical unit scales."""

from itertools import combinations
import math

import numpy as np
import scipy
from scipy.spatial.distance import canberra, pdist

from verify import reference


if __name__ == "__main__":
    print("SciPy", scipy.__version__, scipy.version.git_revision)
    counts = {"string": [0, 0, 0, 0], "callable": [0, 0, 0, 0]}
    for exp in (-1074, -1022, -900, -1, 0, 900, 1020, 1022):
        points = np.array([math.ldexp(i, exp) for i in range(-3, 4)]).reshape(-1, 1)
        for w in (None, 2.0**-600, 0.125, 1., 2.0**600, 2.0**1023):
            weights = None if w is None else [w]
            kwargs = {} if w is None else {"w": weights}
            exact = np.array([float(reference(a, b, weights))
                              for a, b in combinations(points, 2)])
            for name, metric in [("string", "canberra"), ("callable", canberra)]:
                with np.errstate(all="ignore"):
                    observed = pdist(points, metric, **kwargs)
                c = counts[name]
                c[0] += len(observed)
                c[1] += int(np.count_nonzero(observed == exact))
                ok = np.isfinite(observed)
                c[2] += int(np.count_nonzero(~ok))
                if np.any(ok):
                    gap = abs(observed[ok].view(np.int64) - exact[ok].view(np.int64))
                    c[3] = max(c[3], int(gap.max()))
    for name, (total, matched, nonfinite, gap) in counts.items():
        print(f"{name}: {matched}/{total} correctly rounded; {nonfinite} "
              f"unexpected nonfinite; largest finite difference {gap} ULP")
