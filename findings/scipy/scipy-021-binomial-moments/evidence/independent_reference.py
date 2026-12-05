"""Check binomial moments using independent Bernoulli trials and cumulants."""

from decimal import Decimal, localcontext
from fractions import Fraction
import math
import platform

import numpy as np
import scipy
from scipy.stats import bernoulli, binom


def cumulants(p):
    # K(t) = log(1-p+p exp(t)), u(t) = K'(t), u' = u(1-u).
    # Each further cumulant applies u(1-u) d/du to the previous polynomial,
    # evaluated at u(0)=p. Coefficients are in ascending order.
    poly = [0, 1]
    values = []
    for _ in range(4):
        values.append(sum(a * p**j for j, a in enumerate(poly)))
        new = [0] * (len(poly) + 1)
        for j, a in enumerate(poly[1:], 1):
            new[j] += a * j
            new[j + 1] -= a * j
        poly = new
    return values


def show(label, observed, expected):
    ok = math.isclose(observed, expected, abs_tol=0, rel_tol=2e-15)
    print(f"{label}: observed={observed:.17g} reference={expected:.17g} "
          f"{'MATCH' if ok else 'MISMATCH'}")


if __name__ == "__main__":
    print("Python", platform.python_version(), "NumPy", np.__version__,
          "SciPy", scipy.__version__, scipy.version.git_revision)
    near = math.nextafter(1.0, 0.0)
    for name, p in [("near one", near), ("failure-count control", 1-near),
                    ("ordinary control", 0.375),
                    ("float16 near one", np.nextafter(np.float16(1), np.float16(0)))]:
        k1, k2, k3, k4 = cumulants(Fraction(float(p)))
        # Independent summands add their cumulants. The second is the variance.
        show(f"binom(5) {name} variance", binom(np.int8(5), p).var(), float(5*k2))
        skew, excess = bernoulli(p).stats(moments="sk")
        with localcontext() as ctx:
            ctx.prec = 70
            signed_squared_skew = k3**2 / k2**3
            magnitude = (Decimal(signed_squared_skew.numerator)
                         / Decimal(signed_squared_skew.denominator)).sqrt()
            expected_skew = float(-magnitude if k3 < 0 else magnitude)
        show(f"bernoulli {name} skew", skew, expected_skew)
        show(f"bernoulli {name} excess", excess, float(k4/k2**2))
