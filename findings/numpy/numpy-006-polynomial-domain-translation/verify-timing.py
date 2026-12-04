"""Time scalar polynomial evaluation on a baseline build with a candidate mapparms."""
import importlib.util
from pathlib import Path
from statistics import median
import sys
import timeit

from numpy.polynomial import Polynomial, polyutils

spec = importlib.util.spec_from_file_location("candidate_polyutils", Path(sys.argv[1]))
candidate = importlib.util.module_from_spec(spec)
spec.loader.exec_module(candidate)
original = polyutils.mapparms
number = 100_000
print("Microseconds per scalar call to a degree-one Polynomial; median of 5 paired rounds, 100000 calls per sample.")
for name, polynomial, point in [
    ("default", Polynomial([0, 1]), 0.5),
    ("translated", Polynomial([-1e9, 1], domain=[1e9, 1e9+1], window=[1e9+1, 1e9+2]), 1e9+.5)
]:
    timings = {"baseline": [], "patched": []}
    try:
        for index in range(5):
            variants = [("baseline", original), ("patched", candidate.mapparms)]
            if index % 2:
                variants.reverse()
            for label, impl in variants:
                polyutils.mapparms = impl
                seconds = timeit.timeit(lambda: polynomial(point), number=number)
                timings[label].append(seconds * 1e6 / number)
    finally:
        polyutils.mapparms = original
    for label, times in timings.items():
        print(name, label, "median", round(median(times), 3),
              "samples", [round(t, 3) for t in times])
