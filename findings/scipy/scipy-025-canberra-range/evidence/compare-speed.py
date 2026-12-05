"""Alternate clean and patched implementations within one process on a single CPU."""
from importlib.util import module_from_spec, spec_from_file_location
from pathlib import Path
from statistics import median
from timeit import default_timer
import os
import sys

import numpy as np
import scipy.spatial.distance

def load(name, file):
    spec = spec_from_file_location(name, file)
    mod = module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod

roots = [Path(r).resolve() for r in sys.argv[1:]]
os.sched_setaffinity(0, {min(os.sched_getaffinity(0))})
py, native = [], []
for i, tree in enumerate(roots):
    d = tree / "scipy/spatial/distance"
    native.append(load(f"compare{i}._distance_pybind", next(d.glob("_distance_pybind.*.so"))))
    py.append(load(f"scipy.spatial.distance._compare{i}", d/"_distance.py"))
print("Median milliseconds per call in seven alternating rounds. Column order:", [r.name for r in roots])
rng = np.random.default_rng(27)
for n, p in [(768,32),(128,512)]:
    a = rng.normal(size=(n,p))
    w = rng.uniform(size=p)
    for label, fn in [("pdist",lambda i: native[i].pdist_canberra(a)),
                      ("weighted",lambda i: native[i].pdist_canberra(a,w=w)),
                      ("batched",lambda i: py[i].canberra(a[:-1],a[1:]))]:
        samples = [[] for r in roots]
        for rnd in range(8):
            for j in range(len(roots)):
                i=(rnd+j) % len(roots)
                start=default_timer()
                for _ in range(4):
                    fn(i)
                if rnd: samples[i].append((default_timer()-start)*250)
        print(n,p,label,*(f"{median(v):.3f}" for v in samples))
