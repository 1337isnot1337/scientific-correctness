"""Compare two upstream FFT helper files with one NumPy runtime."""

from importlib.util import module_from_spec, spec_from_file_location
from pathlib import Path
from statistics import median
import sys
from timeit import Timer

import numpy as np


def helper(name, path):
    spec = spec_from_file_location(name, Path(path))
    module = module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


before, after = [helper(name, path) for name, path in zip(("before", "after"), sys.argv[1:])]
print("NumPy", np.__version__, "median of 9 alternating process-local timing pairs")
print("method       size spacing       clean us   patch us   ratio")
for func in ("fftfreq", "rfftfreq"):
    for n in (128, 65536):
        for tag, d in [("ordinary", 0.125),
                       ("subnormal", float.fromhex('0x0.10f9525d7ee31p-1022'))]:
            timers = [Timer(lambda f=getattr(mod, func): f(n, d)) for mod in (before, after)]
            count = 300 if n < 1000 else 30
            samples = [[], []]
            with np.errstate(all="ignore"):
                for i in range(9):
                    for j in (i % 2, 1 - i % 2):
                        samples[j].append(timers[j].timeit(number=count) * 1e6 / count)
            t0, t1 = map(median, samples)
            print(f"{func:8s} {n:6} {tag:11s} {t0:9.2f} {t1:10.2f} {t1/t0:7.2f}")
