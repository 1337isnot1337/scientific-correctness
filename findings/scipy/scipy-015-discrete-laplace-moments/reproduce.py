"""Compare discrete Laplace variance and excess kurtosis with Decimal arithmetic."""
from decimal import Decimal, localcontext
import warnings

import numpy as np
import scipy
from scipy.stats import dlaplace


def reference(a):
    # Evaluate the second and fourth central moments before standardization.
    with localcontext() as ctx:
        ctx.prec = 520
        e = Decimal.from_float(float(a)).exp()
        variance = 2*e / (e-1)**2
        fourth = 2*e*(e**2+10*e+1) / (e-1)**4
        return float(variance), float(fourth/variance**2 - 3)


if __name__ == "__main__":
    print("SciPy", scipy.__version__, scipy.version.git_revision, "NumPy", np.__version__)
    for a in (1e-17, 1.0, 180.0, 400.0, 710.0, 720.0, 745.5):
        with warnings.catch_warnings(record=True) as caught:
            warnings.simplefilter("always")
            v, k = dlaplace.stats(a, moments="vk")
        print("a", a, "actual", (float(v), float(k)), "reference", reference(a),
              "warnings", sorted({str(w.message) for w in caught}))
