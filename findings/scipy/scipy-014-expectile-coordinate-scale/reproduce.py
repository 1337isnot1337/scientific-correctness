"""Compare two-observation expectiles with the exact weighted balance equation."""
from fractions import Fraction
import warnings

import numpy as np
import scipy
from scipy.stats import expectile


def check(label, x, weights=None):
    left, right = [Fraction(float(point)) for point in x]
    w0, w1 = [Fraction(w) for w in ([1, 1] if weights is None else weights)]
    for a in (Fraction(1, 4), Fraction(1, 2), Fraction(3, 4)):
        ref = ((1-a)*w0*left + a*w1*right) / ((1-a)*w0 + a*w1)
        with warnings.catch_warnings(record=True) as caught:
            warnings.simplefilter("always")
            value = float(expectile(x, float(a), weights=weights))
        messages = sorted({str(w.message) for w in caught})
        print(label, "alpha", str(a), "observed", repr(value), "reference", repr(float(ref)),
              "warnings", messages)


print("SciPy", scipy.__version__, scipy.version.git_revision, "NumPy", np.__version__)
x = np.array([1_000_000_000, 1_000_000_256], dtype=np.float32)
check("float32, translated", x)
check("float32, origin zero", x-x[0])
check("small float64", np.array([0., 2.**-1020]))
check("opposite large float64", np.array([-2.**1023, 2.**1023]))
check("integer-weight control", np.array([0., 4.]), [3, 1])
