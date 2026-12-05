"""Independent beta-binomial reference via exact sequential predictive probabilities."""

from decimal import Decimal, localcontext
from fractions import Fraction
import math
import platform

import numpy as np
import scipy
from scipy.stats import betabinom


def urn_moments(n, a, b):
    """Propagate a Pólya urn count distribution, then sum its central moments."""
    # An initial Beta(a,b) mixing law updates to Beta(a+s,b+t-s) after
    # s successes in t Bernoulli trials. Integrating the next draw gives
    # success probability (a+s)/(a+b+t).
    a, b = Fraction(float(a)), Fraction(float(b))
    mass = [Fraction(1)]
    for t in range(n):
        nxt = [Fraction()] * (t + 2)
        for s, weight in enumerate(mass):
            nxt[s + 1] += weight * (a + s) / (a + b + t)
            nxt[s] += weight * (b + t - s) / (a + b + t)
        mass = nxt
    assert sum(mass) == 1 and all(p > 0 for p in mass)
    mu = sum(k * p for k, p in enumerate(mass))
    central = [sum((k - mu)**j * p for k, p in enumerate(mass)) for j in (2, 3, 4)]
    var, m3, m4 = central
    with localcontext() as ctx:
        ctx.prec = 85
        var_decimal = Decimal(var.numerator) / Decimal(var.denominator)
        m3_decimal = Decimal(m3.numerator) / Decimal(m3.denominator)
        skew = m3_decimal / (var_decimal * var_decimal.sqrt())
    return (float(mu), float(var), float(skew), float(m4/var**2 - 3))


if __name__ == "__main__":
    print("Python", platform.python_version(), "NumPy", np.__version__,
          "SciPy", scipy.__version__, scipy.version.git_revision)
    examples = [
        ("int8 symmetric", 10, np.int8(100), np.int8(100)),
        ("Python integer control", 10, 100, 100),
        ("rare failure", 1, 1e17, 2.),
        ("rare success reflection", 1, 2., 1e17),
        ("large symmetric", 5, 1e250, 1e250),
        ("small symmetric", 5, 1e-250, 1e-250),
        ("ordinary asymmetric", 6, 2.5, 4.),
    ]
    for label, n, a, b in examples:
        with np.errstate(all="ignore"):
            observed = betabinom(n, a, b).stats(moments="mvsk")
        expected = urn_moments(n, a, b)
        print(f"{label}: n={n}, a={a}, b={b}")
        for name, v, ref in zip(["mean", "variance", "skew", "excess"], observed, expected):
            match = math.isclose(v, ref, rel_tol=2e-14, abs_tol=0)
            print(f"  {name}: {v:.17g} (reference {ref:.17g}) "
                  f"{'MATCH' if match else 'MISMATCH'}")
