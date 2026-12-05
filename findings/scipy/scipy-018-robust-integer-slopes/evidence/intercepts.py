"""Check whether the slope patch also recovers a small additive intercept."""
import numpy as np
import scipy
from scipy import stats

x = 10**18 + 128*np.arange(4, dtype=np.int64)
y = x + 1
print("SciPy", scipy.__version__, scipy.version.git_revision)
for f, methods in [(stats.theilslopes, ("separate", "joint")),
                   (stats.siegelslopes, ("separate", "hierarchical"))]:
    for method in methods:
        r = f(y, x, method=method)
        print(f"{f.__name__} {method}: slope={r.slope:g}, intercept={r.intercept:g}, expected=(1, 1)")
