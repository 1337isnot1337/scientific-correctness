"""Check discrete uniform variance via fair bits and finite population moments."""

from fractions import Fraction
import math
import platform
from statistics import mean, pvariance

import numpy as np
import scipy
from scipy.stats import randint


def show(label, observed, reference):
    expected = float(reference)
    ok = math.isclose(observed, expected, rel_tol=5e-16, abs_tol=0)
    print(f"{label}: observed={observed:.17g} reference={expected:.17g} "
          f"{'MATCH' if ok else 'MISMATCH'}")


if __name__ == "__main__":
    print("Python", platform.python_version(), "NumPy", np.__version__,
          "SciPy", scipy.__version__, scipy.version.git_revision)
    for bits in [8, 31, 32]:
        # Uniform over all bit strings. Bit i contributes 4**i Var(B_i).
        expected = sum(Fraction(4**i, 4) for i in range(bits))
        show(f"uniform {bits}-bit word variance", randint(0, 2**bits).var(), expected)

    for dtype in [int, np.int8, np.int16]:
        a, b = dtype(100), dtype(116)
        points = list(map(Fraction, range(int(a), int(b))))
        mu, var = mean(points), pvariance(points)
        excess = mean((x-mu)**4 for x in points) / var**2 - 3
        actual_mu, actual_var, actual_excess = randint(a, b).stats(moments="mvk")
        show(f"{dtype.__name__} mean", actual_mu, mu)
        show(f"{dtype.__name__} variance", actual_var, var)
        show(f"{dtype.__name__} excess", actual_excess, excess)

    # Translating these five equiprobable integers preserves the variance.
    shift = 10**18
    show("translated width 5 variance", randint.var(shift, shift+5), pvariance(range(5)))
