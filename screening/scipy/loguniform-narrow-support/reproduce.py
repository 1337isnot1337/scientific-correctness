from decimal import Decimal, localcontext
from math import inf, nextafter

import numpy as np
import scipy
from scipy.stats import loguniform


def reference(x, a, b):
    with localcontext() as context:
        context.prec = 80
        x, a, b = map(Decimal.from_float, (x, a, b))
        width = (b / a).ln()
        cdf = (x / a).ln() / width
        return tuple(map(float, (cdf, 1 - cdf, 1 / (x * width))))


a = 2.0**20
x = nextafter(a, inf)
b = nextafter(x, inf)
print(f"SciPy {scipy.__version__}; NumPy {np.__version__}")
for name, x, a, b in [("narrow", x, a, b), ("control", 2.0, 1.0, 4.0)]:
    print(f"{name}: a={a.hex()} x={x.hex()} b={b.hex()}")
    print(f"  log(b) - log(a) = {np.log(b) - np.log(a):.17g}")
    with np.errstate(invalid="ignore", divide="ignore"):
        for method, expected in zip(("cdf", "sf", "pdf"), reference(x, a, b)):
            actual = getattr(loguniform, method)(x, a, b)
            print(f"  {method}: observed={actual:.17g}, reference={expected:.17g}")
