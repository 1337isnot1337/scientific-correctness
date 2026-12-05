"""Public-call and dtype compatibility checks for polynomial.getdomain."""
from decimal import Decimal
from fractions import Fraction
import platform
import warnings

import numpy as np
from numpy.polynomial import Chebyshev, Hermite, HermiteE, Laguerre, Legendre, Polynomial
from numpy.polynomial.polyutils import getdomain


def component_checks():
    total = 0
    for dtype in (np.complex64, np.complex128, np.clongdouble):
        for x, y in [
            ([5, -2, 8], [-3, 4, 1]),
            ([-0., 0.], [0., -0.]),
            ([-0., -0.], [0., 0.]),
            ([1., np.nan], [0., np.inf]),
            ([-np.inf, -0., 1.], [3, np.nan, -1]),
            ([-np.inf, np.inf], [np.inf, -np.inf]),
            ([1, 2], [np.inf, np.inf]),
        ]:
            coords = np.empty(len(x), dtype=dtype)
            coords.real, coords.imag = x, y
            for data in (coords, coords[::-1], coords.tolist() if dtype == np.complex128 else list(coords)):
                source = np.asarray(data)
                output = getdomain(data)
                assert output.dtype == np.result_type(source.dtype, np.complex128)
                assert output.shape == (2,)
                for values, actual in ((source.real, output.real),(source.imag, output.imag)):
                    expected = np.array([values.min(), values.max()])
                    np.testing.assert_equal(actual, expected)
                    zeros = expected == 0
                    np.testing.assert_equal(np.signbit(actual[zeros]), np.signbit(expected[zeros]))
                total += 1
        val = np.array([2-3j], dtype=dtype)[0]
        out = getdomain(val)
        assert out.dtype == np.result_type(dtype,np.complex128)
        np.testing.assert_equal(out, [val,val])
    return total + 3


def real_checks():
    total = 0
    for t in [np.int8, np.uint64, np.float16, np.float32, np.float64, np.longdouble]:
        sample = np.array([5, 2, 17], dtype=t)
        for data in [sample,list(sample),sample[0]]:
            x = np.asarray(data)
            expected_dtype = np.float64 if np.issubdtype(t,np.integer) else t
            result = getdomain(data)
            np.testing.assert_equal(result, [x.min(),x.max()])
            assert result.dtype == expected_dtype
            total+=1
    for x in [[Decimal("1.1"),Decimal("-2.3")],[Fraction(3,7),Fraction(-4,9)]]:
        result = getdomain(x)
        assert result.dtype == object
        assert list(result)==[min(x),max(x)]
        total+=1
    for invalid in ([],np.ones((2,2)),[True,False]):
        try:
            getdomain(invalid)
        except ValueError:
            total+=1
        else:
            raise AssertionError(invalid)
    return total


def extended_checks():
    ext = np.finfo(np.longdouble)
    dbl = np.finfo(np.float64)
    print("fraction bits",dbl.nmant,ext.nmant,"maximum binary exponents",dbl.maxexp,ext.maxexp)
    if ext.nmant>dbl.nmant:
        a = np.ldexp(np.longdouble(1), int(dbl.nmant) + 1)
        roots = np.empty(2,np.clongdouble)
        roots.real = [a,a+1]
        roots.imag = [0,0]
        corners = getdomain(roots)
        np.testing.assert_equal(corners,roots)
        # At a-1, (x-a)*(x-a-1) is 2 exactly, requiring no extra midpoint bit.
        for kind in [Polynomial,Chebyshev,Legendre,Hermite,HermiteE,Laguerre]:
            fitted = kind.fromroots(roots,domain=None)
            np.testing.assert_equal(fitted.domain,roots)
            np.testing.assert_allclose(fitted(a-1),2,atol=1e-17,rtol=1e-17)
        print("Six polynomial bases recovered the analytic value 2")
    if ext.maxexp > dbl.maxexp:
        pts = np.zeros(2,np.clongdouble)
        edge = np.ldexp(np.longdouble(1), int(dbl.maxexp) + 8)
        small = np.ldexp(np.longdouble(1), int(dbl.minexp)-int(dbl.nmant)-8)
        pts.real=[-edge,edge]
        pts.imag=[-small,small]
        np.testing.assert_equal(getdomain(pts),pts)
        print("Finite coordinates beyond both ends of the binary64 exponent range were retained")


if __name__ == "__main__":
    print(platform.python_version(),"NumPy",np.__version__,platform.machine())
    with warnings.catch_warnings(record=True) as caught:
        warnings.simplefilter("always")
        print(component_checks(),"complex compatibility checks")
        print(real_checks(),"real, object and invalid-input checks")
        extended_checks()
    assert not caught, caught
    print("No runtime warnings")
