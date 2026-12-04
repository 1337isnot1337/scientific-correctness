import importlib.util
from statistics import median
import sys
from time import perf_counter, process_time

import numpy as np

def load_distance(name, path):
    spec = importlib.util.spec_from_file_location(f"sklearn.metrics._audit_{name}", path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module.nan_euclidean_distances


variants = {name: load_distance(name, path)
            for name, path in zip(("baseline", "patch"), sys.argv[1:], strict=True)}


rng = np.random.default_rng(21748)
for dtype in (np.float32, np.float64):
    for n_features in (20, 200):
        X = rng.normal(size=(2000, n_features)).astype(dtype)
        Y = rng.normal(size=(1500, n_features)).astype(dtype)
        for points in (X, Y):
            points[rng.random(points.shape) < 0.15] = np.nan
        for distance in variants.values():
            distance(X, Y)
        wall = {name: [] for name in variants}
        cpu = {name: [] for name in variants}
        for trial in range(6):
            for name in (list(variants) if trial % 2 == 0 else list(reversed(variants))):
                cpu_start = process_time()
                wall_start = perf_counter()
                variants[name](X, Y)
                wall[name].append(perf_counter() - wall_start)
                cpu[name].append(process_time() - cpu_start)
        for name in variants:
            print(f"{name} {np.dtype(dtype)} rows=(2000,1500) features={n_features}: "
                  f"wall {median(wall[name]):.6f}s, CPU {median(cpu[name]):.6f}s")
