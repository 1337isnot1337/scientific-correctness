"""statsmodels Anderson-Darling statistic becomes infinite for one large value.

anderson_statistic evaluates log(F(y)) + log(1 - F(y)) from the CDF value F(y).
In float64 the normal CDF rounds to exactly one about 8.3 standard deviations
above the mean, so log(1 - F) is -inf and the statistic is infinite, although
its exact value is finite and can be small. The lower tail does not round until
about -38 standard deviations, so negating the data gives the correct value.
normal_ad then reports a p-value of 0.

Each reference evaluates the same statistic with 40-digit arithmetic (mpmath).
The reference p-value applies normal_ad's own approximation to that statistic.
"""

import mpmath as mp
import numpy as np
from scipy import stats

import statsmodels
from statsmodels.stats.diagnostic import anderson_statistic, normal_ad

mp.mp.dps = 40


def exact_a2(x, loc=None, scale=None, ddof=1):
    x = np.sort(np.asarray(x, dtype=float))
    n = len(x)
    if loc is None:
        m = mp.fsum(mp.mpf(v) for v in x) / n
        s = mp.sqrt(mp.fsum((mp.mpf(v) - m) ** 2 for v in x) / (n - ddof))
    else:
        m, s = mp.mpf(loc), mp.mpf(scale)
    w = [(mp.mpf(v) - m) / s for v in x]
    total = mp.fsum((2 * i - 1) * (mp.log(mp.ncdf(w[i - 1])) + mp.log(mp.ncdf(-w[n - i])))
                    for i in range(1, n + 1))
    return float(-n - total / n)


def ad_pvalue(a2, n):
    # The approximation used by normal_ad (D'Agostino and Stephens 1986).
    a = a2 * (1 + 0.75 / n + 2.25 / n**2)
    if a < 0.2:
        return 1 - np.exp(-13.436 + 101.14 * a - 223.73 * a**2)
    if a < 0.34:
        return 1 - np.exp(-8.318 + 42.796 * a - 59.938 * a**2)
    if a < 0.6:
        return np.exp(0.9177 - 4.279 * a - 1.38 * a**2)
    if a <= 13:
        return np.exp(1.2937 - 5.709 * a + 0.0186 * a**2)
    return 0.0


print("statsmodels", statsmodels.__version__)
w = 8.0
while stats.norm.cdf(w) < 1.0:
    w += 0.001
v = 30.0
while stats.norm.cdf(-v) > 0.0:
    v += 0.001
print(f"scipy.stats.norm.cdf(w) rounds to 1 from w = {w:.3f} and to 0 from w = {-v:.3f}")
print()

n = 999
quantiles = stats.norm.ppf((np.arange(1, n + 1) - 0.5) / n)
y = np.append(quantiles, 10.0)
print("999 normal quantiles plus one observation at 10")
print(f"  largest standardized value {(y.max() - y.mean()) / y.std(ddof=1):.2f}")
ref = exact_a2(y)
print(f"  {'call':<58} {'A2':>18} {'p-value':>8}")
for label, (a2, p) in (("normal_ad(y)", normal_ad(y)), ("normal_ad(-y)", normal_ad(-y)),
                       ("exact", (ref, ad_pvalue(ref, len(y))))):
    print(f"  {label:<58} {float(a2):>18.12g} {p:>8.4g}")
loc, scale = stats.norm.fit(y)
for label, a2 in (
    ("anderson_statistic(y, dist=stats.norm, fit=False, (0, 1))",
     anderson_statistic(y, dist=stats.norm, fit=False, params=(0, 1))),
    ("exact, N(0, 1)", exact_a2(y, 0, 1)),
    ("anderson_statistic(y, dist=stats.norm, fit=True)",
     anderson_statistic(y, dist=stats.norm, fit=True)),
    ("exact, maximum likelihood fit", exact_a2(y, loc, scale)),
):
    print(f"  {label:<58} {float(a2):>18.12g}")
print()

print("Normal samples of 9,999 values plus one value at 9")
print(f"  {'seed':>4} {'max z':>6} {'A2 of x':>8} {'p of x':>7} {'A2 of -x':>9} {'p of -x':>8} {'exact A2':>9} {'exact p':>8}")
for seed in range(3):
    x = np.append(np.random.default_rng(seed).normal(size=9999), 9.0)
    z = (x.max() - x.mean()) / x.std(ddof=1)
    a2, p = normal_ad(x)
    a2n, pn = normal_ad(-x)
    ref = exact_a2(x)
    print(f"  {seed:>4} {z:>6.2f} {a2:>8.4g} {p:>7.3g} {a2n:>9.4f} {pn:>8.3g} {ref:>9.4f} {ad_pvalue(ref, len(x)):>8.3g}")
print()

print("Control: the same quantiles without the extreme observation")
ref = exact_a2(quantiles)
print(f"  normal_ad {float(normal_ad(quantiles)[0]):.12g}, exact {ref:.12g}")
