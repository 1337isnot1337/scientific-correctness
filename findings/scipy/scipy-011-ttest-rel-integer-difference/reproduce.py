from fractions import Fraction
from math import hypot, sqrt

import numpy as np
import scipy
from scipy import stats


def reference(a, b):
    differences = [int(x) - int(y) for x, y in zip(a, b)]
    n = len(differences)
    mean = Fraction(sum(differences), n)
    squared_deviations = sum((x - mean)**2 for x in differences)
    statistic = float(mean) / sqrt(squared_deviations / (n * (n - 1)))
    # For Student's t with two degrees of freedom, the lower-tail CDF has
    # the closed form 1/2 + t/(2*sqrt(2 + t**2)).
    pvalue = 0.5 + 0.5 * statistic / hypot(statistic, sqrt(2))
    return differences, statistic, pvalue


print(f"SciPy {scipy.__version__} ({scipy.version.git_revision}); NumPy {np.__version__}")
for dtype, a, b in (
    (np.uint8, [3, 5, 8], [4, 7, 11]),
    (np.int8, [-128, -127, -126], [-1, 1, 3]),
    (np.int64, [-2**63] * 3, [1, 2**62, 2**63 - 1]),
    (np.uint64, [2**63 - 1, 2**63 - 2, 2**63 - 3], [2**63] * 3),
    (np.int64, [2**55, 2**55 + 3, 2**55 + 6], [2**55 + 1, 2**55 + 5, 2**55 + 9]),
):
    a = np.asarray(a, dtype=dtype)
    b = np.asarray(b, dtype=dtype)
    differences, statistic, pvalue = reference(a, b)
    result = stats.ttest_rel(a, b, alternative="less")
    print(f"{a.dtype}: exact differences {differences}")
    print(f"  observed   t={result.statistic:.14g}, p={result.pvalue:.14g}")
    print(f"  reference  t={statistic:.14g}, p={pvalue:.14g}")
