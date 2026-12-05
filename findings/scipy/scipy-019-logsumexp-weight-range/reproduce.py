from decimal import Decimal, localcontext
import warnings

import numpy as np
import scipy
from scipy.special import logsumexp


print(f"SciPy {scipy.__version__}, {scipy.version.git_revision}; NumPy {np.__version__}")

for exponents, weights in [
    ([1001.0, 1000.0], [1e-250, 1e250]),
    ([1001.0, 1000.0], [1e-250, -1e250]),
    ([1001.0, 1000.0], [1e-310, 1e308]),
    ([1001.0, 1000.0], [1e-310, -1e308]),
    ([1.0, 0.0], [1e-250, 1e250]),
    ([1001.0, 1000.0], [1.0, 1.0]),
    # Separate limit: the shifted exponential underflows before weighting.
    ([1000.0, 250.0], [1e-200, 1e250]),
]:
    with localcontext() as context:
        context.prec = 90
        weighted_sum = sum(
            Decimal.from_float(w) * Decimal.from_float(a).exp()
            for a, w in zip(exponents, weights)
        )
        expected = float(abs(weighted_sum).ln())
        expected_sign = 1 if weighted_sum > 0 else -1

    with warnings.catch_warnings(record=True) as caught:
        warnings.simplefilter("always")
        observed, sign = logsumexp(exponents, b=weights, return_sign=True)
    print(f"a={exponents}, b={weights}")
    print(f"  observed=({observed:.15g}, {sign:+g})")
    print(f"  reference=({expected:.15g}, {expected_sign:+d})")
    if caught:
        print(f"  warnings={[str(w.message) for w in caught]}")
