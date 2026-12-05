"""Independent checks for clongdouble rectangles and polynomials with dyadic roots."""

import math
import platform

import numpy as np
from numpy.polynomial import Polynomial, polyutils


def cartesian(real, imag):
    out = np.empty(len(real), dtype=np.clongdouble)
    out.real, out.imag = real, imag
    return out


def show(label, observed, expected):
    print(f"{label}: observed={observed} expected={expected} match={observed == expected}")


if __name__ == "__main__":
    wide = np.longdouble
    two = wide(2)
    print("Python", platform.python_version(), "NumPy", np.__version__,
          np.version.git_revision, platform.machine())
    print("float64 fraction bits", np.finfo(np.float64).nmant,
          "longdouble fraction bits", np.finfo(wide).nmant)
    if np.finfo(wide).nmant < 62:
        raise SystemExit("Some dyadic test coordinates require 62 fraction bits at 1.")

    # Neither of these opposite corners is itself an input.
    h = two**-62
    x = cartesian([1+h, 1+3*h], [1+4*h, 1+h])
    lower, upper = polyutils.getdomain(x)
    show("ordinary rectangle lower real relative to 1", lower.real-1, h)
    show("ordinary rectangle lower imaginary relative to 1", lower.imag-1, h)
    show("ordinary rectangle upper real relative to 1", upper.real-1, 3*h)
    show("ordinary rectangle upper imaginary relative to 1", upper.imag-1, 4*h)

    A = two**57
    roots = cartesian([A, A+4], [0, 0])
    with np.errstate(all="ignore"):
        auto = Polynomial.fromroots(roots, domain=None)
        explicit = Polynomial.fromroots(roots, domain=roots)
        for offset in [0, 2, 4]:
            ref = offset * (offset-4)
            show(f"large roots inferred at +{offset}", auto(A+offset), ref)
            show(f"large roots explicit at +{offset}", explicit(A+offset), ref)

    # Eight distinct roots flank the evaluation point in four symmetric pairs.
    # Multiplying each pair gives -(j*h)**2 for j=1..4.
    A = 1 + two**-52
    indices = [0, 1, 2, 3, 5, 6, 7, 8]
    roots = cartesian([A+i*h for i in indices], [0]*len(indices))
    target, ref = A+4*h, math.factorial(4)**2 * h**8
    print("eight-root exact reference", ref)
    for label, domain in [("inferred", None), ("explicit", roots[[0, -1]])]:
        with np.errstate(all="ignore"):
            p = Polynomial.fromroots(roots, domain=domain)
            ratio = p(target) / ref
        show(f"ordinary-scale {label} ratio to exact product", ratio, 1)
    real_domain = polyutils.getdomain(roots.real)
    show("real longdouble width control", real_domain[1]-real_domain[0], 8*h)
