"""An inferred domain for two exactly represented complex roots."""
import platform

import numpy as np
from numpy.polynomial import Polynomial, polyutils


if __name__ == "__main__":
    print(f"NumPy {np.__version__} {np.version.git_revision}; {platform.machine()}")
    bits = np.finfo(np.longdouble).nmant
    print("fraction bits: float64", np.finfo(np.float64).nmant, "longdouble", bits)
    if bits < 56:
        raise SystemExit("This midpoint example requires at least 56 fraction bits.")

    base = np.longdouble(2)**57
    roots = np.zeros(2, dtype=np.clongdouble)
    roots.real = base, base+4
    mid = base+2
    inferred = polyutils.getdomain(roots)
    print("inferred corner dtype:", inferred.dtype)
    print("width of supplied roots:", roots.real[1]-roots.real[0])
    print("width of inferred domain:", inferred.real[1]-inferred.real[0])
    # At the midpoint, the monic polynomial is exactly (2)(-2).
    print("exact integer product:", 2*(2-4))
    with np.errstate(all="ignore"):
        print("inferred-domain polynomial at midpoint:",
              Polynomial.fromroots(roots, domain=None)(mid))
        print("explicit-domain polynomial at midpoint:",
              Polynomial.fromroots(roots, domain=roots)(mid))
