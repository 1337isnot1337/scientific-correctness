"""Exact reference based on beta-binomial factorial moments."""
from decimal import Decimal, localcontext
from fractions import Fraction
import platform
import warnings

import numpy as np
import scipy
from scipy.stats import betabinom


def as_fraction(x):
    if isinstance(x, (int, np.integer)):
        return Fraction(int(x))
    return Fraction(float(x))


def reference(n, a, b):
    n, a, b = int(n), as_fraction(a), as_fraction(b)
    f = Fraction(1)
    fac = []
    for j in range(4):
        f *= (n-j)*(a+j)/(a+b+j)
        fac.append(f)
    mean, f2, f3, f4 = fac
    m2 = f2 + mean
    m3 = f3 + 3*f2 + mean
    m4 = f4 + 6*f3 + 7*f2 + mean
    var = m2 - mean**2
    if var == 0:
        return float(mean),0.,np.nan,np.nan
    c3 = m3 - 3*mean*m2 + 2*mean**3
    c4 = m4 - 4*mean*m3 + 6*mean**2*m2 - 3*mean**4
    with localcontext() as ctx:
        ctx.prec = 85
        def dec(f):
            return Decimal(f.numerator)/Decimal(f.denominator)
        return float(mean),float(dec(var)),float(dec(c3)/(dec(var)**Decimal("1.5"))),float(dec(c4/var**2-3))


cases = [
    ("symmetric integer shapes", np.int8(10),np.int8(100),np.int8(100)),
    ("moderate integer overflow", np.uint16(170),np.uint16(40000),np.uint16(39000)),
    ("one trial, very unequal shapes",1,1.e17,2.),
    ("many trials, very unequal shapes",33,1.e21,.5),
    ("broad prior",50,.03,.03),
    ("extreme mixed-width integers",7,np.uint64(2**63),np.int64(7)),
    ("overflowing concentration",10,1.5e308,1.5e308),
    ("tiny concentration",10,1e-310,3e-310),
    ("concentrated asymmetric",np.int64(1000000),6e180,8e180),
    ("reflected endpoint",8,.5,3e100),
    ("adjacent floating shapes",4,np.nextafter(1.,0.),1.),
    ("adjacent big floating shapes",17,1.e100,np.nextafter(1.e100,np.inf)),
    ("adjacent integer shapes",9,2**60,2**60+1),
    ("vanishing limiting excess",1000000,.5,1.5),
    ("finite excess near double limit",1,2.8e-309,.5),
    ("reflected finite excess near double limit",2,.5,2.85e-309),
    ("infinite excess",3,5e-324,.5),
    ("zero trials",0,.5,5.),
    ("many trials with subnormal probability",2**60,1e-20,1e308),
    ("many trials with subnormal complementary probability",2**60,1e308,1e-20),
    ("large variance and strong skew",1e160,1e-20,1.5),
    ("overflowing variance",1e160,.5,1.5),
]
if __name__ == "__main__":
    print(platform.python_version(),"NumPy",np.__version__,"SciPy",scipy.__version__)
    bad=0
    for label,n,a,b in cases:
        with warnings.catch_warnings(record=True) as seen:
            warnings.simplefilter("always")
            values = tuple(map(float,betabinom.stats(n,a,b,moments="mvsk")))
            np.testing.assert_equal(betabinom.mean(n,a,b), values[0])
        expected = reference(n,a,b)
        match = np.isclose(values,expected,rtol=2e-14,atol=0,equal_nan=True)
        print(label, "matched" if all(match) else "DIFF",
              [(k,x,y) for k,x,y,o in zip("mvsk",values,expected,match) if not o],
              len(seen),"warnings")
        bad += not all(match)
    print("rows with differing moments",bad,"of",len(cases))
    raise SystemExit(bool(bad))
