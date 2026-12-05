"""Compare periodic interpolation on epoch ticks with exact, normalized phases."""
from fractions import Fraction
import warnings

import numpy as np


def show(label, x, xp, fp, period):
    value = period.item() if isinstance(period, np.generic) else period
    cycle = abs(Fraction(value))
    phase = lambda a: [Fraction(v) % cycle for v in np.asarray(a).tolist()]
    knots = sorted(zip(phase(xp), fp))
    wrapped = [(knots[-1][0]-cycle, knots[-1][1]), *knots,
               (knots[0][0]+cycle, knots[0][1])]
    expected = []
    for t in phase(x):
        for (left, u), (right, v) in zip(wrapped, wrapped[1:]):
            if left <= t < right:
                expected.append(float(Fraction(u)+(t-left)*(Fraction(v)-u)/(right-left)))
                break
    with warnings.catch_warnings(record=True) as observed:
        warnings.simplefilter("always")
        actual = np.interp(x, xp, fp, period=period)
    print(label)
    print("  expected", expected)
    print("  actual  ", actual.tolist())
    for item in observed:
        print("  warning ", str(item.message))


if __name__ == "__main__":
    print("NumPy", np.__version__, np.version.git_revision)
    k = np.arange(4, dtype=np.int64)
    show("Translated integer queries", 10**18+k, k.astype(float), [0, 1, 2, 3], 4.)
    show("Translated integer knots", k, 10**18+k, [0, 1, 2, 3], 4.)
    show("Fractional period", 10**18+np.arange(5), [0., 1., 2.], [0, 2, 4], 2.5)
    show("Nanosecond queries in a one-second cycle", 1700000000000000000+64*np.arange(5),
         [0., 256., 500000000.], [0, 1, 0], 1e9)
    show("Most-negative int8 period", [0., 16., 32., 64., 96., 112.],
         [0., 32., 64., 96.], [0, 1, 2, 3], np.int8(-128))
    show("Large phases even after reduction", 10**18+k, 10**18+k, [0, 1, 2, 3], 2*10**18)
