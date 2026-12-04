"""Time baseline and patched percentile implementations on the same CPU arrays."""
import importlib.util
from statistics import median
import sys
import timeit

import numpy as np
from sklearn.utils import stats

spec = importlib.util.spec_from_file_location("sklearn.utils._weighted_candidate", sys.argv[1])
candidate = importlib.util.module_from_spec(spec)
spec.loader.exec_module(candidate)
x = np.arange(1024, dtype=float)
w = np.ones_like(x)
ranks = np.arange(101)
for name, calculate in [
    ("one weighted median", lambda m: m._weighted_percentile(x, w, 50, average=True)),
    ("101 sorted quantiles", lambda m: m._weighted_percentile_1d_sorted(x, w, ranks)),
]:
    samples = {"baseline": [], "patched": []}
    for i in range(5):
        cases = [("baseline", stats), ("patched", candidate)]
        for label, module in cases[::(-1 if i % 2 else 1)]:
            seconds = timeit.timeit(lambda: calculate(module), number=150)
            samples[label].append(seconds * 1e6 / 150)
    for label, times in samples.items():
        print(name, label, "median microseconds", round(median(times), 2),
              "samples", [round(t, 2) for t in times])
