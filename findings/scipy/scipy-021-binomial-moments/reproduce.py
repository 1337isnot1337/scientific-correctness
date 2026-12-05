"""Exact finite-support reference for binomial and Bernoulli moments."""

from decimal import Decimal, localcontext
from fractions import Fraction
from math import comb

import numpy as np
import scipy
from scipy.stats import bernoulli, binom


def reference(n, probability):
    p = Fraction(float(probability))
    mass = [comb(n, k) * p**k * (1 - p) ** (n - k) for k in range(n + 1)]
    assert sum(mass) == 1
    mu = sum(k * w for k, w in enumerate(mass))
    second, third, fourth = [
        sum((k - mu) ** r * w for k, w in enumerate(mass)) for r in (2, 3, 4)
    ]
    if not second:
        return float(mu), 0.0, np.nan, np.nan
    with localcontext() as context:
        context.prec = 85
        var = Decimal(second.numerator) / Decimal(second.denominator)
        mu3 = Decimal(third.numerator) / Decimal(third.denominator)
        skew = mu3 / (var * var.sqrt())
        excess = fourth / second**2 - 3
        return float(mu), float(var), float(skew), float(excess)


if __name__ == "__main__":
    print("SciPy", scipy.__version__, "NumPy", np.__version__)
    p = np.nextafter(1.0, 0.0)
    for n, prob in [
        (5, p),
        (5, 1 - p),
        (np.int8(5), np.nextafter(np.float16(1), np.float16(0))),
    ]:
        actual = binom.var(n, prob)
        print(
            f"binom n={int(n)}, p={float(prob):.17g}: variance {actual:.17g}, "
            f"exact reference {reference(int(n), prob)[1]:.17g}"
        )
    for prob in [p, 0.5]:
        actual = bernoulli.stats(prob, moments="sk")
        expected = reference(1, prob)
        print(
            f"bernoulli p={prob:.17g}: skew {actual[0]:.17g} (reference {expected[2]:.17g}), "
            f"excess kurtosis {actual[1]:.17g} (reference {expected[3]:.17g})"
        )
