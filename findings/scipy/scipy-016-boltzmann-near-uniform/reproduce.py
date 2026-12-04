"""Compare scipy.stats.boltzmann to direct enumeration of its finite support."""

from decimal import Decimal, localcontext
from itertools import accumulate
import warnings

import numpy as np
import scipy
from scipy.stats import boltzmann


def reference(rate, n, probabilities, precision=100):
    with localcontext() as ctx:
        ctx.prec = precision
        a = Decimal.from_float(float(rate))
        weights = [(-k*a).exp() for k in range(n)]
        total = sum(weights)
        pmf = [w/total for w in weights]
        cdf = [w/total for w in accumulate(weights)]
        quantiles = [next(k for k, v in enumerate(cdf) if v >= Decimal.from_float(q))
                     for q in probabilities]
        mean = sum(k*p for k, p in enumerate(pmf))
        if n == 1:
            moments = [mean, 0, Decimal('NaN'), Decimal('NaN')]
        else:
            def central(r):
                return sum((k-mean)**r*p for k, p in enumerate(pmf))
            var = central(2)
            moments = [mean, var, central(3)/(var*var.sqrt()), central(4)/var**2-3]
        return tuple(np.array(item, dtype=float) for item in (pmf, cdf, quantiles, moments))


if __name__ == '__main__':
    np.set_printoptions(precision=16)
    print('SciPy', scipy.__version__, 'NumPy', np.__version__)
    q = [0.1, 0.4, 0.6, 0.9]
    for rate in [1e-17, 1e-12, 0.25]:
        n = 4
        d = boltzmann(rate, n)
        k = np.arange(n)
        expected = reference(rate, n, q)
        with warnings.catch_warnings(record=True) as caught:
            warnings.simplefilter('always')
            actual = [d.pmf(k), d.cdf(k), d.ppf(q), d.stats(moments='mvsk')]
        print(f'\nrate={rate}, N={n}, q={q}')
        for name, obs, ref in zip(['PMF', 'CDF', 'PPF', 'mvsk'], actual, expected):
            print(name, 'observed', np.asarray(obs))
            print(name, 'reference', ref)
        if caught:
            print('warnings:', ', '.join(sorted({str(w.message) for w in caught})))
