"""Compare two robust regressions with exact pairwise slopes."""
from fractions import Fraction
from itertools import combinations
from statistics import median

import numpy as np
import scipy
from scipy import stats

print("SciPy", scipy.__version__, scipy.version.git_revision, "NumPy", np.__version__)
for x0, y0 in [(0, 0), (2**53, 0), (10**18, 0), (0, 10**18)]:
    x = [x0 + i for i in range(4)]
    y = [y0 + 7*i for i in range(4)]
    pairs = [Fraction(y[j]-y[i], x[j]-x[i]) for i, j in combinations(range(4), 2)]
    print(f"x offset={x0}, y offset={y0}, six exact slopes={list(map(int, pairs))}")
    x, y = np.array(x, dtype=np.int64), np.array(y, dtype=np.int64)
    t, s = stats.theilslopes(y, x), stats.siegelslopes(y, x)
    print(f"  exact={median(pairs)}, Theil={t.slope:g}, "
          f"Theil interval=[{t.low_slope:g}, {t.high_slope:g}], Siegel={s.slope:g}")

x = np.arange(4, dtype=np.int64) + 2**53
y = .5*np.arange(4, dtype=np.float64)
print(f"mixed types: Theil={stats.theilslopes(y, x).slope:g}, "
      f"Siegel={stats.siegelslopes(y, x).slope:g}, exact=0.5")

x = np.arange(5, dtype=np.int64) + 2**53
x = np.ma.array(x, mask=[False, False, True, False, False])
y = np.array([0, 7, -100, 21, 28])
for fun in (stats.mstats.theilslopes, stats.mstats.siegelslopes):
    print(f"masked {fun.__name__}={fun(y, x).slope:g}, exact=7")
