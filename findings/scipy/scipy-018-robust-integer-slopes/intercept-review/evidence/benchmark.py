"""Median time for one call on large int64 coordinates, in milliseconds."""
from statistics import median
from timeit import repeat

import numpy as np
from scipy import stats

for n in (64, 256, 768):
    k = np.arange(n, dtype=np.int64)
    x = 10**18 + 5*k
    y = x + (k % 7) - 2
    for estimator, method in ((stats.theilslopes, "separate"), (stats.theilslopes, "joint"),
                              (stats.siegelslopes, "separate"), (stats.siegelslopes, "hierarchical")):
        times = repeat(lambda: estimator(y, x, method=method), number=1, repeat=5)
        print(n, estimator.__name__, method, round(1000*median(times), 3))
