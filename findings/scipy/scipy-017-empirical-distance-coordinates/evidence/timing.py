"""Pass original and patched _stats_py.py using a compatible SciPy build."""
import importlib.util
import sys
from statistics import median
from timeit import timeit

import numpy as np


def load(name, path):
    spec = importlib.util.spec_from_file_location('scipy.stats.' + name, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


old, new = (load(name, path) for name, path in zip(('original_stats', 'draft_stats'), sys.argv[1:]))
rng = np.random.default_rng(1234)
epoch = 1_700_000_000_000_000_000
for n in (16, 4096):
    vals = rng.integers(0, n*4, size=(2,n), dtype=np.int64)
    for label, data in [('float64', vals.astype(float)), ('small int64', vals),
                        ('nanoseconds', vals + epoch)]:
        calls = 100 if n == 16 else 12
        times = [[], []]
        for k in range(6):
            for i in ((0,1) if k % 2 == 0 else (1,0)):
                f = (old, new)[i].wasserstein_distance
                times[i].append(timeit(lambda: f(*data), number=calls) * 1e6 / calls)
        a,b = map(median, times)
        print(f'{label:12} n={n:4d} {a:9.2f} -> {b:9.2f} us   {b/a:.2f}x')
