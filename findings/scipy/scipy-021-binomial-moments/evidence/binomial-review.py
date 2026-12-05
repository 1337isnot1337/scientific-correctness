"""Independent checks on public SciPy distribution methods."""
from fractions import Fraction
import itertools
import math
import platform
import warnings

import numpy as np
import scipy
from scipy.stats import bernoulli, binom


def bernoulli_checks():
    ps = [0., 1., .5, 2.**-34, 1.-2.**-34, np.nextafter(1., 0.), 2.**-600,
          np.finfo(float).smallest_subnormal]
    with warnings.catch_warnings(record=True) as seen:
        warnings.simplefilter("always")
        actual = [bernoulli.moment(k, p) for k, p in itertools.product(range(1, 9), ps)]
    expected = ps * 8
    print("Unshifted raw moments:", sum(x == y for x, y in zip(actual, expected)),
          "of", len(expected), "exact;", len(seen), "warnings")
    assert actual == expected and not seen
    b = type(bernoulli)(b=1, name="review", badvalue=-77.)
    np.testing.assert_equal(b.stats([-.5, .25], moments="m"), [-77., .25])
    print("Customized badvalue and valid mean matched")
    grid = np.array([ps[0], ps[1], ps[2], ps[5]])
    result = bernoulli(grid[:, None], loc=[2, 5]).moment(4)
    expected = [[float((1-Fraction(p))*a**4+Fraction(p)*(a+1)**4) for a in (2,5)]
                for p in grid]
    np.testing.assert_allclose(result, expected, rtol=3e-15)
    print("Eight shifted and frozen raw moments matched")
    p = 1.-2.**-30
    for n in (1, 7, 65):
        x = np.arange(n+1)
        weights = [Fraction(math.comb(n,i))*Fraction(p)**i*(1-Fraction(p))**(n-i)
                   for i in range(n+1)]
        mean = sum(int(i)*w for i,w in zip(x,weights))
        v, third, fourth = [sum((int(i)-mean)**j*w for i,w in zip(x,weights)) for j in (2,3,4)]
        exact = [float(mean), float(v), float(third) / float(v)**1.5,
                 float(fourth / v**2 - 3)]
        np.testing.assert_allclose(binom(n,p).stats(moments="mvsk"), exact, rtol=4e-15)
    print("Exact finite-support central moments matched at n = 1, 7, 65")



if __name__ == "__main__":
    print(platform.python_version(), "NumPy", np.__version__, "SciPy", scipy.__version__)
    bernoulli_checks()
