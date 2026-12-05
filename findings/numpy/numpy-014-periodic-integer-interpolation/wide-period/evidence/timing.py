"""Median elapsed time for 100,000 public interpolation queries."""
from statistics import median
from timeit import repeat
import numpy as np

if __name__ == '__main__':
    start = 10**18
    period = 2*start
    small = np.arange(100000, dtype=np.int64)
    offsets = np.arange(0, 100016, 16, dtype=np.int64)
    fp = np.sin(np.arange(offsets.size))
    cases = [
        ("small coordinates inside knot range", small, offsets, fp),
        ("translated cluster, integer-valued response", start+small, start+offsets, np.rint(8191*fp)),
        ("translated cluster, floating response", start+small, start+offsets, fp),
        ("sparse integer knots", start+97443129*small, [2, start+5, period-2], [-1., 1., 0.]),
        ("mixed integer queries and floating knots", start+small,
         np.array([0., 1000., 1e18+16384, 1e18+131072]), [3., .5, 0., 1.]),
    ]
    for name, x, xp, amplitudes in cases:
        np.interp(x, xp, amplitudes, period=period)
        times = repeat(lambda: np.interp(x, xp, amplitudes, period=period), repeat=7, number=3)
        print(f"{name}: {1000*median(times)/3:.3f} ms")
