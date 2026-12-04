"""Compare Kaiser window center samples to the defining Bessel series."""
from decimal import Decimal, localcontext
import warnings

import numpy as np


def bessel_i0(x):
    term = total = Decimal(1)
    z = x*x/4
    k = 0
    while True:
        k += 1
        term *= z / (k*k)
        next_total = total+term
        if next_total == total:
            return total
        total = next_total


with localcontext() as ctx:
    ctx.prec = 80
    print('NumPy', np.__version__, np.version.git_revision)
    beta = Decimal(800)
    for size in (9, 4097):
        with warnings.catch_warnings(record=True) as caught:
            warnings.simplefilter('always')
            w = np.kaiser(size, float(beta))
        j = size//2
        coef = (1 - (Decimal(1)/j)**2).sqrt()
        neighbor = bessel_i0(beta*coef) / bessel_i0(beta)
        print('length', size, 'NaN count', np.isnan(w).sum())
        print('center, neighbor observed', w[j], w[j-1])
        print('center, neighbor reference', 1, float(neighbor))
        print('warnings', sorted({str(r.message) for r in caught}))
