# SCIPY-016 · SciPy can report a mean above 27 million for a distribution on 0 through 3

With four possible outcomes and rate `1e-12`, `scipy.stats.boltzmann` returns a mean of 27,756,036.256835938. Directly summing the four weighted outcomes gives 1.49999999999875. At rate `1e-17`, all four probability masses are NaN and the default sampler can return −1. Both rates satisfy the documented positive-rate requirement. [SciPy API](https://docs.scipy.org/doc/scipy/reference/generated/scipy.stats.boltzmann.html) · [Registry review #69](https://github.com/1337isnot1337/scientific-correctness/issues/69)

## Reproduction

SciPy 2.0.0.dev0+git20261204.9ab5b97, NumPy 2.7.0.dev0+git20261204.f14ff1a, CPython 3.14 on Linux. The SciPy revision was the upstream development tip at verification on December 4, 2026. [Pinned implementation](https://github.com/scipy/scipy/blob/9ab5b97f7ac7fa68a509d511010999a590abf2ef/scipy/stats/_discrete_distns.py#L1116-L1180) · [Environment and commands](evidence/commands.md)

```python
from scipy.stats import boltzmann

print(boltzmann.mean(1e-12, 4))
d = boltzmann(1e-17, 4)
print(d.pmf([0, 1, 2, 3]))
print(d.ppf([0.1, 0.4, 0.6, 0.9]))
```

| Quantity | Observed | Direct enumeration, rounded to float64 |
| --- | --- | --- |
| Mean, rate 1e−12 | 27,756,036.256835938 | 1.49999999999875 |
| Variance, rate 1e−12 | 5.5512527165838066e19 | 1.25 |
| PMF, rate 1e−17 | [NaN, NaN, NaN, NaN] | [0.25, 0.25, 0.25, 0.25] |
| Quantiles, rate 1e−17 | [−1, −1, −1, −1] | [0, 1, 2, 3] |
| Skewness, rate 1e−17 | NaN | 1.520526224699857e−17 |
| Excess kurtosis, rate 1e−17 | NaN | −1.36 |

For each integer from 0 through 3, the reference evaluates the weight $w_k=\exp(-\lambda k)$ and divides by the sum of the four weights. The mean and central moments use those normalized probabilities. The quantile is the first support point where their cumulative sum reaches the requested probability. These sums use 100-digit Decimal arithmetic on the actual floating-point rate. At rate 0.25 the original implementation agrees closely with this same reference. [Reproducer](reproduce.py) · [Actual and expected output](evidence/baseline-output.txt)

## Cause and proposed fix

At rate 1e−17, both $\exp(-\lambda)$ and $\exp(-4\lambda)$ round to one in float64. The PMF and CDF then divide zero by zero. The quantile calculation loses the same normalization factor and can give −1 for an interior probability. At rate 1e−12, the mean subtracts two terms of order $10^{12}$. Errors in their denominators swamp the actual mean. The variance and standardized moments suffer similar cancellation. [Documented formulas at the tested revision](https://github.com/scipy/scipy/blob/9ab5b97f7ac7fa68a509d511010999a590abf2ef/doc/source/tutorial/stats/discrete_boltzmann.rst)

The draft evaluates exponential and logarithmic differences with `expm1` and `log1p`. For upper quantiles it compares the remaining probability directly. For moments, write the log of the total weight as $\log N + f(N\lambda)-f(\lambda)$, where $f(x)=\log((1-e^{-x})/x)$. Its first four derivatives, with alternating signs, give the cumulants. For $N\lambda\leq1$ the draft evaluates derivatives of the Taylor series of $f$ through degree 32. For larger arguments it uses scaled geometric formulas. The work per parameter pair is independent of the support size. [Proposed patch and regression tests](fix.patch)

Five added tests fail on the original version, including inverse-transform sampling and an upper-tail quantile. All 503 tests in the two discrete-distribution modules pass after the patch. An additional 66 finite-support comparisons cover singleton distributions, subnormal rates, the transition between formulas, ordinary rates, and upper-tail probabilities. The controls also check broadcasting. Independent registry review is open. [Baseline tests](evidence/baseline-tests.txt) · [Patched tests](evidence/patched-tests.txt) · [Patched output](evidence/patched-output.txt) · [Control script](verify_controls.py) · [Control output](evidence/controls.txt)

## Earlier work

Evgeni Burovski explicitly flagged possible Boltzmann accuracy problems in a 2013 draft checking higher moments. That draft closed unmerged. Its Boltzmann implementation hunk edits docstring spacing. The discussion leaves the parameter regime and cause unspecified. This is prior art for the concern about moment accuracy. [SciPy PR #2821](https://github.com/scipy/scipy/pull/2821) · [Changed files](https://github.com/scipy/scipy/pull/2821/files)

Warren Weckesser fixed probability leaking past the upper support bound in 2018. The examples here use points inside the corrected support. A later report mentioning the PMF traced its observed difference to an OpenBLAS version change. SciPy also corrected the rate parameter name used by its fitting interface. [Upper-bound fix #8760](https://github.com/scipy/scipy/pull/8760) · [OpenBLAS diagnosis #20110](https://github.com/scipy/scipy/issues/20110#issuecomment-1957870379) · [Fitting fix #16752](https://github.com/scipy/scipy/pull/16752)

The December 4 search covered SciPy issues and pull requests, including comments, cross-repository issue searches, release notes, commit searches and the distribution file’s history. It found no earlier reproducer of the small-rate probability or quantile failure, or a correction for the cancellation on the development branch. The search log preserves queries, matching records, and the related threads examined. [Prior-art record](evidence/prior-art.json)
