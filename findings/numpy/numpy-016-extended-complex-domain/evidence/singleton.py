import numpy as np
from numpy.polynomial import Polynomial

a = np.float64(2**57)
x = np.nextafter(a, np.inf)
with np.errstate(all="ignore"):
    print("NumPy", np.__version__, "expected", x-a)
    print("inferred domain", Polynomial.fromroots([a], domain=None)(x))
    print("explicit domain", Polynomial.fromroots([a], domain=[a, x])(x))
    print("ordinary single root", Polynomial.fromroots([2.], domain=None)(3.))
