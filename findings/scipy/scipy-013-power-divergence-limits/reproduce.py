from decimal import Decimal, localcontext
from math import erfc, sqrt

import numpy as np
import scipy
from scipy.stats import power_divergence


def reference(observed, expected, exponent):
    """Evaluate the defining power divergence with Decimal arithmetic."""
    with localcontext() as ctx:
        # Support the smallest positive binary64 sample in the test matrix.
        ctx.prec = 400
        lam = Decimal.from_float(float(exponent))
        statistic = Decimal(0)
        for x, y in zip(observed, expected):
            x, y = Decimal.from_float(float(x)), Decimal.from_float(float(y))
            if lam == 0:
                statistic += 2 * x * (x / y).ln()
            elif lam == -1:
                statistic += 2 * y * (y / x).ln()
            else:
                statistic += 2 * x * (((lam * (x / y).ln()).exp() - 1)
                                      / (lam * (lam + 1)))
        return float(statistic)


def main():
    print(f"SciPy {scipy.__version__}, NumPy {np.__version__}")
    observed = [23, 17]
    expected = [20, 20]
    adjacent = np.nextafter(0., 1.)
    for exponent in (0., 1e-15, -1e-15, 1e-17, adjacent,
                     -1., -1. + 2.**-52, -1. - 2.**-52):
        statistic, pvalue = power_divergence(observed, expected, lambda_=exponent)
        target = reference(observed, expected, exponent)
        # The chi-square distribution with one degree of freedom is Z**2.
        target_pvalue = erfc(sqrt(target / 2))
        print(f"{exponent:.17g}  statistic {statistic:.16g}, p {pvalue:.16g}"
              f"  reference {target:.16g}, p {target_pvalue:.16g}")


if __name__ == "__main__":
    main()
