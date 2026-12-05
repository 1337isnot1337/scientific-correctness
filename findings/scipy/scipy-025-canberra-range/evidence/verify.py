"""Exact Canberra distances for finite binary64 data and weighted observations."""

from fractions import Fraction
import math
import platform

import numpy as np
import scipy
from scipy.spatial.distance import canberra, cdist, pdist


def reference(left, right, weights=None):
    weights = [1] * len(left) if weights is None else weights
    terms = []
    for a, b, w in zip(left, right, weights):
        a, b, w = map(lambda x: Fraction(float(x)), (a, b, w))
        total = abs(a) + abs(b)
        terms.append(w * abs(a - b) / total if total else Fraction(0))
    return sum(terms, start=Fraction(0))


def observe(a, b, w):
    a, b = np.array(a, dtype=np.float64), np.array(b, dtype=np.float64)
    kwargs = {} if w is None else {"w": np.array(w, dtype=np.float64)}
    x = np.stack((a, b))
    with np.errstate(all="ignore"):
        return (
            canberra(a, b, **kwargs),
            cdist(x[:1], x[1:], "canberra", **kwargs)[0, 0],
            cdist(x[:1], x[1:], canberra, **kwargs)[0, 0],
            pdist(x, "canberra", **kwargs)[0],
            pdist(x, canberra, **kwargs)[0],
        )


if __name__ == "__main__":
    print("Python", platform.python_version(), "NumPy", np.__version__,
          "SciPy", scipy.__version__, scipy.version.git_revision)
    t, tiny = 2.0**1022, math.ulp(0.0)
    top = np.finfo(np.float64).max
    examples = [
        ("base units", [3], [2], None),
        ("scaled units", [3*t], [2*t], None),
        ("opposite signs", [2*t], [-2*t], None),
        ("negative distinct", [-3*t], [-2*t], None),
        ("adjacent large", [top], [math.nextafter(top, 0)], None),
        ("adjacent subnormals", [tiny], [2*tiny], None),
        ("mixed weighted", [3*t, 2*t, 0, t], [2*t, -2*t, 0, 0], [.5, .25, 2, 0]),
        ("zero weight", [2*t, 3], [-2*t, 2], [0, 1]),
        ("overflow in weight times numerator", [3], [1], [2.0**1023]),
        ("underflow in weight times numerator", [2.0**-600], [0], [2.0**-600]),
        ("identity and two zeros", [top, 0], [top, 0], [1, 2]),
    ]
    matches = [0]*5
    print("Order: scalar, cdist string, cdist callable, pdist string, pdist callable")
    for name, a, b, w in examples:
        exact = float(reference(a, b, w))
        actual = observe(a, b, w)
        good = [math.isclose(v, exact, rel_tol=3e-15, abs_tol=0) for v in actual]
        matches = [count + int(ok) for count, ok in zip(matches, good)]
        print(f"{name}: reference {exact:.17g}, observed "
              + " ".join(f"{v:.17g}" for v in actual))
    print(f"Matched cases out of {len(examples)}:", matches)
    # One-dimensional nearest neighbor, with both samples in the same units.
    candidates = [15/8, 3]
    for scale in [1, t]:
        with np.errstate(all="ignore"):
            d = cdist([[2*scale]], [[v*scale] for v in candidates], "canberra")[0]
        ref = [float(reference([2*scale], [v*scale])) for v in candidates]
        print(f"common scale {scale:.6g}: distances {d.tolist()}, reference {ref}, "
              f"selected candidate {candidates[int(np.argmin(d))]}, expected {15/8}")
