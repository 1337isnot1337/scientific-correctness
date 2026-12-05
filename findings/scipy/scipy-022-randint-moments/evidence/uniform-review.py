"""Independent checks on public SciPy distribution methods."""
from fractions import Fraction
import itertools
import platform

import numpy as np
import scipy
from scipy.stats import randint


def uniform_checks():
    dtypes = [np.int8, np.uint8, np.int16, np.uint16, np.int32, np.uint32,
              np.int64, np.uint64]
    groups = {}
    skipped = 0
    max_ulp = np.zeros(3)
    for lhs, rhs in itertools.product(dtypes, repeat=2):
        A, B = np.iinfo(lhs), np.iinfo(rhs)
        points = [A.min, A.max-17, A.max//2, 2, 6, 125]
        for a in points:
            for b in [B.max, B.max//2, a+1, a+15, -a+1, 129]:
                if not (a < b and B.min <= b <= B.max):
                    continue
                low, high = lhs(a), rhs(b)
                d = b-a
                reference = [float(Fraction(a+b-1,2)),
                             float(Fraction(d**2-1,12)),
                             float(Fraction(-6*(d**2+1),5*(d**2-1))) if d > 1 else -np.inf]
                with np.errstate(all="ignore"):
                    mean, var, skew, kurt = randint(low, high).stats(moments="mvsk")
                observed = np.array([mean,var,kurt])
                if np.all(np.isnan(observed)):
                    skipped+=1
                    continue
                if d==1:
                    assert kurt == -np.inf
                    reference[2]=0.
                    observed[2]=0.
                assert skew == 0
                np.testing.assert_allclose(observed,reference,rtol=5e-16,atol=0)
                err=np.abs(observed-reference)/np.abs(np.spacing(reference))
                max_ulp=np.maximum(max_ulp,err)
                k=(lhs.__name__,rhs.__name__)
                groups[k]=groups.get(k,0)+1
    print("Mixed endpoint cases matching reference:", sum(groups.values()),
          "across",len(groups),"dtype pairs; rejected before moment dispatch:", skipped)
    print("Largest errors (ULP) for mean, variance, excess kurtosis:", max_ulp.tolist())



if __name__ == "__main__":
    print(platform.python_version(), "NumPy", np.__version__, "SciPy", scipy.__version__)
    uniform_checks()
