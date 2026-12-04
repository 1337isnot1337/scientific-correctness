"""Compare public polynomial predictions with the unique affine map over rationals."""
from fractions import Fraction

import numpy as np
from numpy.polynomial import Polynomial, polyutils

print("NumPy", np.__version__, np.version.git_revision)
for dtype, base in [(np.float64, 10**9), (np.float32, 2**14), (np.float64, 0)]:
    domain = np.array([base, base + 1], dtype=dtype)
    window = domain + 1
    x = np.array([base, base + 0.5, base + 1], dtype=dtype)
    polynomial = Polynomial([-base, 1], domain=domain, window=window)
    a, b, c, d = map(lambda t: Fraction(float(t)), (*domain, *window))
    scale = (d - c) / (b - a)
    offset = c - scale * a
    expected = [float(offset + scale * Fraction(float(t)) - base) for t in x]
    print(dtype.__name__, "base", base)
    print("parameters", list(map(float, polyutils.mapparms(domain, window))),
          "exact", [float(offset), float(scale)])
    print("mapped endpoints", polyutils.mapdomain(domain, domain, window).tolist(),
          "exact", window.tolist())
    print("polynomial", polynomial(x).tolist(), "exact", expected)
