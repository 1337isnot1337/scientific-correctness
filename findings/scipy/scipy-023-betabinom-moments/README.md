# SCIPY-023 · Beta-binomial moments can put the mean outside the support

A beta-binomial count from ten trials must lie between 0 and 10. With equal shape parameters, successes and failures are interchangeable, so the mean must be exactly 5. SciPy reports a mean of −17.86 and a variance of −41.60 when both shape parameters are stored as eight-bit integers. Using the same values as Python integers gives the expected results.

```python
import numpy as np
from scipy.stats import betabinom

print(betabinom.stats(10, np.int8(100), np.int8(100)))
print(betabinom.stats(10, 100, 100))
print(betabinom.var(1, 1e17, 2.))
print(betabinom.var(1, 2., 1e17))
```

| Quantity | SciPy 1.18.1 and development | Reference, rounded for display |
| --- | ---: | ---: |
| Mean, 10 trials with two `int8(100)` shape parameters | −17.8571428571 | 5 |
| Variance, same experiment | −41.6048237477 | 2.61194029851 |
| Variance, one trial with shapes `(1e17, 2.)` | 0 | 2e−17 |
| Variance after exchanging the two shapes | 2e−17 | 2e−17 |
| Skewness, one trial with shapes `(1e17, 2.)` | −∞ | −223606797.749979 |
| Excess kurtosis, five trials with both shapes `1e250` | NaN | −0.4 |
| Excess kurtosis, five trials with both shapes `1e-250` | NaN | −2 |

With one trial the count has just two possible values. Their probabilities are `a/(a+b)` and `b/(a+b)`, so the variance is their product. Swapping the shapes reflects the count and must preserve that variance. The standalone example sums the beta-binomial probabilities over the entire support using exact rational arithmetic. Both the official PyPI 1.18.1 wheel and SciPy’s development tip on December 5, 2026 UTC reproduced the discrepancies. The final replay used `79534f609a31` with native binaries from `6f9fede65849`. The intervening commits changed Python code for quasi-Monte Carlo scaling and signal windows, an array helper, and tests. All 794 installed tracked Python files matched the replay revision before the patch. [Distribution definition](https://docs.scipy.org/doc/scipy/reference/generated/scipy.stats.betabinom.html) · [Example](reproduce.py) · [Release output](evidence/repro-release.txt) · [Development output](evidence/repro-head.txt) · [Environment and digests](evidence/source-check.txt)

## Cause and draft patch

The implementation adds the shapes before promoting them. In signed eight-bit arithmetic their sum wraps from 200 to −56. With highly unequal floating-point shapes, the computed success probability can round to exactly 1. Subtracting it from 1 then erases the probability of failure. The kurtosis formula also multiplies and divides high powers of the shapes; on valid inputs that arithmetic can overflow or underflow even when the standardized moment is small. [Pinned implementation](https://github.com/scipy/scipy/blob/79534f609a31941fc6076542cf0916400f4ac44d/scipy/stats/_discrete_distns.py#L256-L278)

The draft keeps binary exponents separate when calculating shape and trial-count products. For `s = a+b` and `h = ab/s²`, the variance is `n h (s+n)/(s+1)`. This expression uses both shape parameters directly. The excess kurtosis is evaluated as the limiting beta excess kurtosis plus its finite-trial correction, aligning the exponents before summing. The patch also preserves the sign of skewness when two integer shapes differ by less than one floating-point spacing, and returns undefined standardized moments at zero trials. [Draft and regression tests](fix.patch) · [Fourth-moment derivation](evidence/algebra.md) · [Patched reproduction](evidence/repro-patched.txt)

**Tradeoffs and scope.** On this machine, requesting all four statistics for 10,000 parameter pairs took a median of 0.67 ms on the development baseline and 2.16 ms with the draft. The measurements cover NumPy on Linux x86-64. The draft addresses the public mean, variance, skewness and excess kurtosis. A separate issue in generic raw-moment reconstruction remains visible on both versions. For example, the fourth raw moment for one trial with shapes `(1e-200, 1.)` rounds to `1e-200`, but `betabinom.moment(4, 1, 1e-200, 1.)` returns zero. [Timing measurements](evidence/timing.txt) · [Commands](evidence/commands.md)

## Prior art

In 2023, Warren Weckesser reported a casting exception when requesting kurtosis with integer shapes. The merged fix promoted a kurtosis accumulator. Matt Haberland explicitly warned during review that intermediate integer operations could still overflow. This record supplies a concrete negative mean and variance for that previously identified mechanism. Earlier work on the original distribution corrected skewness algebra and the convention used for kurtosis. The searches found no exact earlier report of the floating-point variance or kurtosis examples above. [Original report](https://github.com/scipy/scipy/issues/18026) · [Overflow warning on PR #18029](https://github.com/scipy/scipy/pull/18029#issuecomment-1442536921) · [Original implementation and review](https://github.com/scipy/scipy/pull/10876) · [Independent prior-art review](evidence/prior-art.md) · [Search record](evidence/searches.txt)

## Independent review

Three AI agents using the same model separately reviewed scientific validity, the patch and prior art. The validity reviewer generated exact probabilities through a sequential Pólya-urn calculation. Eight of 28 comparisons failed on both the release and development baseline. All 28 matched with the draft. [Independent reference](evidence/urn_reference.py) · [Release](evidence/urn-release.txt) · [Development](evidence/urn-head.txt) · [Patched](evidence/urn-patched.txt)

The patch reviewer independently applied the draft at `6f9fede65849`. The registry then replayed the same patch at `79534f609a31`, including the reviewer’s 22 reference cases and 240 near-overflow checks. Nine of ten regression cases failed before the implementation change. All ten passed afterward, and both discrete-distribution test modules passed all 508 cases. The review also tested adjacent integer shapes, rare outcomes and kurtosis near the largest finite floating-point value. [Independent patch review](evidence/patch-review.md) · [Baseline failures](evidence/test-head.txt) · [Patched suite](evidence/test-patched.txt) · [Latest reference grid](evidence/patch-checks-latest.txt) · [Latest boundary checks](evidence/boundary-latest.txt) · [Registry review #87](https://github.com/1337isnot1337/scientific-correctness/issues/87)
