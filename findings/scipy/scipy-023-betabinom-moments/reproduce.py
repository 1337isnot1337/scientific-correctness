"""Compare SciPy beta-binomial moments with the exact mass on counts 0..n."""
from fractions import Fraction
from math import comb, prod, sqrt

import numpy as np
import scipy
from scipy.stats import betabinom


def reference(n, a, b):
    n = int(n)
    a, b = (Fraction(int(x) if isinstance(x, np.integer) else x) for x in (a, b))

    def rising(x, count):
        return prod(x+i for i in range(count))

    denominator = rising(a+b, n)
    mass = [comb(n, k)*rising(a, k)*rising(b, n-k)/denominator for k in range(n+1)]
    assert sum(mass) == 1
    mean = sum(k*w for k, w in enumerate(mass))
    v, m3, m4 = [sum((k-mean)**j*w for k, w in enumerate(mass)) for j in (2, 3, 4)]
    return float(mean), float(v), float(m3/v)/sqrt(float(v)), float(m4/v**2-3)


def display(values):
    return " ".join(f"{x:.17g}" for x in values)


if __name__ == "__main__":
    print(f"SciPy {scipy.__version__}, NumPy {np.__version__}; mean variance skew excess")
    for n, a, b in [
        (10, np.int8(100), np.int8(100)),
        (10, 100, 100),
        (1, 1e17, 2.),
        (1, 2., 1e17),
        (5, 1e250, 1e250),
        (5, 1e-250, 1e-250),
    ]:
        print(f"n={n!r}, a={a!r}, b={b!r}")
        with np.errstate(all="ignore"):
            print("observed ", display(betabinom.stats(n, a, b, moments="mvsk")))
        print("reference", display(reference(n, a, b)))
