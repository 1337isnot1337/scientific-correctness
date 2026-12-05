from statistics import median
from timeit import repeat

import numpy as np

rng = np.random.default_rng(121)
for size in (32, 1024, 20000):
    values = rng.random(size)
    def histogram():
        return np.histogram_bin_edges(values, bins="stone", range=(-1.0, 2.0))
    histogram()
    times = repeat(histogram, number=3, repeat=9)
    print(f"{size} observations, median milliseconds per call: {1000 * median(times) / 3:.3f}")
