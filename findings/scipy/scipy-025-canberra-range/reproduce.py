"""Test whether changing a common scale reverses nearest-neighbor ordering."""
from fractions import Fraction
import platform

import numpy as np
import scipy
from scipy.spatial.distance import canberra, cdist, pdist

print("Python", platform.python_version(), "NumPy", np.__version__, "SciPy", scipy.__version__)
print("SciPy revision", scipy.version.git_revision)
q = Fraction(2)
candidates = [Fraction(15, 8), Fraction(3)]
print("Expected distances:", [str(abs(q-x)/(abs(q)+abs(x))) for x in candidates])
for scale in (1., 2.**1022):
    points = np.array(candidates, dtype=float)[:, None] * scale
    with np.errstate(over="ignore", invalid="ignore"):
        values = cdist([[2.*scale]], points, metric="canberra")[0]
        other = canberra([3.*scale], [2.*scale])
    print("Scale", scale, "distances", values.tolist(), "nearest candidate",
          candidates[int(values.argmin())], "scalar(3, 2)", other)
for u, v, weight, expected in [(3., 1., 2.**1023, 2.**1022),
                                (2.**-600, 0., 2.**-600, 2.**-600)]:
    with np.errstate(over="ignore", under="ignore"):
        result = pdist([[u], [v]], metric="canberra", w=[weight])[0]
    print("Weighted pair", result, "reference", expected)
