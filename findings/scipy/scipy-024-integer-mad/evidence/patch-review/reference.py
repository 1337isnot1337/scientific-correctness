"""Independent exact MAD reference and wide-integer data."""

from fractions import Fraction
from random import Random


def median(values):
    values = sorted(values)
    n = len(values)
    return (values[(n - 1) // 2] + values[n // 2]) / 2


def reference(xs):
    data = list(map(Fraction, map(int, xs)))
    center = median(data)
    return float(median([abs(x - center) for x in data]))


def samples(lo, hi):
    rng = Random(3819)
    for n in (1, 2, 3, 4, 5, 8, 15, 16):
        for origin in [lo + 32, hi - 32, (lo + hi) // 2]:
            for trial in range(4):
                xs = [origin + rng.randrange(-12, 13) for _ in range(n)]
                if trial == 1 and n >= 3:
                    xs[0] = lo
                if trial == 2 and n >= 3:
                    xs[-1] = hi
                if trial == 3 and n >= 5:
                    xs[:2] = [lo, hi]
                rng.shuffle(xs)
                yield xs
    yield [hi, hi, lo, lo, hi - 1, lo + 1]
    yield [hi, lo + 1, lo, lo + 3, lo + 5]
    yield [lo, hi - 1, hi, hi - 3, hi - 5]
    yield [lo, lo + 1, hi - 1, hi]
