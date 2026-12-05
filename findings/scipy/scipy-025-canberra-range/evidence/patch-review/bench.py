"""Indicative CPU timings for the ordinary (well-scaled) input path."""

from statistics import median
from time import process_time
import numpy as np
from scipy.spatial.distance import canberra, pdist

rng = np.random.default_rng(27)
for n, p in [(768, 32), (128, 512)]:
    a = rng.normal(size=(n, p))
    w = rng.uniform(size=p)
    for f in [
        lambda: pdist(a, "canberra"),
        lambda: pdist(a, "canberra", w=w),
        lambda: canberra(a[:-1], a[1:]),
    ]:
        f()
        times = []
        for _ in range(11):
            start = process_time()
            f()
            times.append(process_time() - start)
        print(n, p, f"{median(times) * 1000:.3f} ms")
