import statistics
import timeit

import numpy as np
from scipy.stats import betabinom

for count in (1, 10000):
    a = np.linspace(.25, 12, count)
    b = a[::-1].copy()
    for moments in ("m", "mvsk"):
        stmt = lambda: betabinom.stats(10, a, b, moments=moments)
        iters = 150 if count == 1 else 25
        times = timeit.repeat(stmt, repeat=5, number=iters)
        print(count, moments, f"{1e6*statistics.median(times)/iters:.1f} us per call")
