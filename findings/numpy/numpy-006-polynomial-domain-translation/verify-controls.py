"""Independent rational references for polynomial domain offsets and evaluations."""
from decimal import Decimal
from fractions import Fraction
from itertools import product
from random import Random

import numpy as np
from numpy.polynomial import Polynomial, polyutils


def rational(x):
    return Fraction(float(x))


def reference(domain, window):
    a, b = map(rational, domain)
    c, d = map(rational, window)
    slope = (d - c) / (b - a)
    return c - slope * a, slope


maps = 0
for dtype, origin, exponents in [(np.float16, 2**6, (-3, 0, 1)),
                                  (np.float32, 2**14, (-15, 0, 15)),
                                  (np.float64, 2**28, (-100, 0, 100))]:
    for exponent, sign, scale, shift, step in product(
        exponents, (-1, 1), (-3, -1, .5, 1, 2, 3), (-1, 0, 1), (-1, 1)
    ):
        unit = 2.**exponent
        x = np.array([sign * origin, sign * origin + 2], dtype=dtype) * unit
        window = scale * x + shift * unit
        dom, win = x[::step], window[::step]
        offset, slope = reference(dom, win)
        measured = polyutils.mapparms(dom, win)
        assert type(measured[0]) is dtype and type(measured[1]) is dtype
        assert tuple(map(rational, measured)) == (offset, slope)
        np.testing.assert_array_equal(polyutils.mapdomain(dom, dom, win), win)
        points = np.array([x[0], x[0] + unit, x[1]], dtype=dtype)
        constant = -rational(x[0]) * slope
        expected = [float(constant + offset + slope*rational(t)) for t in points]
        p = Polynomial([float(constant), 1.], domain=dom, window=win)
        np.testing.assert_array_equal(p(points), expected)
        maps += 1
print(f"{maps} exactly representable affine maps passed for coefficients, endpoints and polynomial evaluations.")

rng = Random(1977)
count = improved = 0
for dtype, origin in [(np.float32, 2**14), (np.float64, 2**28)]:
    for _ in range(2000):
        a = rng.choice([-1, 1]) * (origin + rng.randint(-99, 99))
        b = a + rng.randint(1, 23)
        c = rng.choice([-1, 1]) * (origin + rng.randint(-99, 99))
        d = c + rng.choice([-1, 1])*rng.randint(1, 23)
        domain, window = np.array([a, b], dtype=dtype), np.array([c, d], dtype=dtype)
        a, b = domain
        c, d = window
        target, _ = reference(domain, window)
        old = (b*c - a*d)/(b-a)
        result, _ = polyutils.mapparms(domain, window)
        actual_error, old_error = abs(rational(result)-target), abs(rational(old)-target)
        assert actual_error <= old_error, (domain, window, target, old, result)
        count += 1
        improved += actual_error < old_error
print(f"{count} seeded finite maps checked for absolute intercept error. {improved} improved, {count-improved} tied.")

for scalar in (int, Fraction, Decimal, complex, np.longdouble, np.clongdouble):
    dom, win = [scalar(i) for i in (1, 3)], [scalar(i) for i in (5, 11)]
    assert polyutils.mapparms(dom, win) == (2, 3)
base = 2**100
assert polyutils.mapparms([base, base+1], [base+1, base+2]) == (1., 1.)
print("Integer, rational, decimal, complex, extended-precision and large Python integer controls passed.")
