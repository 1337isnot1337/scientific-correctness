import timeit
import numpy as np
from scipy.stats import median_abs_deviation as mad

rng = np.random.default_rng(75)
for dims in ((63,), (200000,), (500, 127)):
    x = rng.integers(0, 1000, size=dims, dtype=np.int64)
    for offset in (0, 2**60):
        arr = x + offset
        runner = timeit.Timer(lambda: mad(arr, axis=-1))
        n = 80 if dims == (63,) else 8
        print(
            dims,
            offset,
            round(min(runner.repeat(repeat=5, number=n)) / n * 1e6, 1),
            "microseconds",
        )
