"""Check integer overflow in the denominator with a small event count."""
from fractions import Fraction
from math import erfc, sqrt

import numpy as np
from scipy import stats

n, events, observed = 2_100_000, 3, 2
k = n // 2
x = stats.CensoredData(uncensored=np.ones(observed), right=np.full(k-observed, 2))
y = stats.CensoredData(uncensored=np.ones(events-observed),
                       right=np.full(k-events+observed, 2))
variance = Fraction(k*k*events*(n-events), n*n*(n-1))
z = (observed - events/2)/sqrt(variance)
result = stats.logrank(x, y)
print(f"n={n}, events={events}, exact variance={variance}")
print(f"Exact numerator={k*k*events*(n-events)}")
print(f"Exact denominator={n*n*(n-1)}, int64 max={np.iinfo('int64').max}")
print(f"Expected z={z:.16g}, p={erfc(z/sqrt(2)):.16g}")
print(f"Actual   z={result.statistic:.16g}, p={result.pvalue:.16g}")
