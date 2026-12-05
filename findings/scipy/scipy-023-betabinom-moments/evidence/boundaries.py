"""Exercise sharp kurtosis and symmetry boundaries of the reviewed patch."""
import math
import warnings
import numpy as np
from scipy.stats import betabinom
from check import reference


if __name__ == '__main__':
    count=0
    with warnings.catch_warnings(record=True) as caught:
        warnings.simplefilter("always")
        for s in [0.10,.25,.41,.50,.75,.99,1.00,1.02,2.,4.,10.,100.]:
            for f in [0.96,0.99,1.01,1.05,1.10]:
                a=f*5.57e-309*s
                for n in (1,2,3,16):
                    expected=reference(n,a,s)[-1]
                    actual=betabinom.stats(n,a,s,moments='k')
                    assert actual == expected or math.isclose(actual,expected,rel_tol=2e-14)
                    count+=1
        print(count,"near-overflow excess-kurtosis checks passed;",len(caught),"warnings")
        assert not caught
    for shapes in ((3,15/7,48/7), (60,8475/151,25500/151)):
        actual=betabinom.stats(*shapes,moments='k')
        expected=reference(*shapes)[-1]
        print("Zero-crossing control",shapes,"computed",actual,"reference",expected)
        assert abs(actual - expected) < 5e-16
    n=np.array([[1],[7],[25]])
    a=np.array([.125,4,1e160])
    b=np.array([130,4,.25])
    obs=betabinom(n,a,b,loc=3).stats(moments="mvsk")
    refl=betabinom(n,b,a).stats(moments="mvsk")
    np.testing.assert_allclose(obs[0]+refl[0],np.broadcast_to(n+3,(3,3)),rtol=2e-15)
    for i in (1,2,3):
        np.testing.assert_allclose(obs[i],(-1 if i==2 else 1)*refl[i],rtol=2e-15,atol=0)
    print("Frozen 3x3 broadcast with reflected shapes preserved all four moment identities")
