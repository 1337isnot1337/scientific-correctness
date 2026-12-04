"""Check the continuous range of shape parameters and sum PMF moments directly."""
from decimal import Decimal, localcontext

import numpy as np
from scipy.stats import dlaplace

from reproduce import reference


def sum_moments(a):
    with localcontext() as ctx:
        ctx.prec = 100
        shape = Decimal.from_float(float(a))
        q = (-shape).exp()
        mass, second, fourth = Decimal(1), Decimal(0), Decimal(0)
        pk = Decimal(2)
        for j in range(1, max(3, int(180/a) + 3)):
            pk *= q
            mass += pk
            second += pk * j**2
            fourth += pk * j**4
        second /= mass
        fourth /= mass
        return float(second), float(fourth / second**2 - 3)


def check(actual, expected):
    for x, y in zip(actual, expected):
        np.testing.assert_allclose(x, y, rtol=4e-14, atol=0)


if __name__ == "__main__":
    small = np.exp2(np.arange(-520, 1, 4, dtype=float))
    large = np.r_[np.arange(.125, 4, .125), np.arange(4., 755., 2.5),
                  709.8, 710.4, 710.48, 720., 745., 745.5, 746., 1000.]
    values = np.unique(np.r_[small, large])
    var, kurt = dlaplace.stats(values, moments="vk")
    with np.errstate(over="raise", invalid="raise", divide="raise"):
        np.testing.assert_equal(dlaplace.var(values), var)
        mean, skew = dlaplace.stats(values, moments="ms")
        np.testing.assert_equal(mean, np.zeros_like(values))
        np.testing.assert_equal(skew, np.zeros_like(values))
    direct = 0
    for a, v, k in zip(values, var, kurt):
        check((v, k), reference(a))
        if a >= .125:
            check((v, k), sum_moments(a))
            direct += 1
    for dtype in (np.float16, np.float32, np.float64, np.int16, np.uint16):
        frozen = dlaplace(dtype(4), loc=7)
        mean, v, skew, k = frozen.stats("mvsk")
        assert mean == 7 and skew == 0
        check((v, k), reference(4.))
        check([frozen.std()], [np.sqrt(reference(4.)[0])])
    print(len(values), "shape values matched the 520-digit central-moment reference.")
    print(direct, "shapes also matched direct 100-digit probability sums.")
    print("Vector, frozen, location, dtype and floating-point range checks passed.")
