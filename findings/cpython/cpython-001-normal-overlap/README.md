# CPYTHON-001 · Nearly equal standard deviations can give the wrong normal overlap

Python’s `statistics.NormalDist.overlap` reports **46.7193%** overlap for two normal distributions whose densities overlap by **45.3255%**. Their means are 0 and 1.5. Their standard deviations are 1 and the next representable float above 1. With means 0 and 12, the computed overlap is about **16,051 times** the reference. Both examples reproduce on Python 3.15.2, the latest stable release checked on December 4, 2026, and on CPython main at `47a261d`. [Release output](evidence/release-output.txt) · [Main output](evidence/baseline-output.txt) · [Registry review #71](https://github.com/1337isnot1337/scientific-correctness/issues/71)

## Reproduction

```python
from math import nextafter
from statistics import NormalDist

a = NormalDist(0, 1)
for mean in (1.5, 12):
    b = NormalDist(mean, nextafter(1.0, 2.0))
    print(a.overlap(b))
```

| Means | Returned on release and main | Direct integration of the two densities |
| --- | ---: | ---: |
| 0 and 1.5 | 0.46719279265744396 | 0.45325470475373647 |
| 0 and 12 | 0.00003167124183378611 | 0.0000000019731752900754045 |

The API defines overlap as the shared area of the two normal densities. The reference integrates their pointwise minimum with 90-digit arithmetic. For the two rows, the omitted tails are bounded by the mass of the narrower normal outside the integration interval, less than $6\times10^{-89}$. With exactly equal standard deviations of one, the analytic answer is $\operatorname{erfc}(|\mu_1-\mu_2|/(2\sqrt 2))$ and gives a separate continuity check. [Reproducer and quadrature](reproduce.py) · [Python documentation](https://docs.python.org/3.15/library/statistics.html#statistics.NormalDist.overlap) · [Inman and Bradley’s paper cited by CPython](https://doi.org/10.1080/03610928908830127)

## Why it happens

The implementation finds where the two densities cross, then evaluates their cumulative probabilities at the crossings. For means 0 and 12, one crossing lies very close to 6. In float64, CPython computes it as `(-12.0 + 12.000000000000004) / 4.440892098500626e-16`, which is **8**. The inputs, products and final coefficient are all within the normal floating-point range. The error comes from subtracting nearly equal terms to find the crossing. [Pinned implementation](https://github.com/python/cpython/blob/47a261dafc5b84bc1e639d017286e51c1a503183/Lib/statistics.py#L1314-L1329)

A second example isolates the choice of origin. With equal means and standard deviations 1 and 2, the overlap is 0.6773254311652314. Changing both means from zero to $2^{55}$ makes Python return 1. At that coordinate the two computed crossing locations round to the mean. Translation preserves the shared area. [Output for both origins](evidence/baseline-output.txt)

## Draft correction

The draft measures distances from the narrower normal’s mean and expresses each crossing in standard-deviation units. Let $r=s/t$ be the ratio of narrower to wider standard deviation, $d$ the absolute mean separation divided by $t$, $v=1-r^2$, $L=2\log(t/s)$ and $h=\sqrt{d^2+vL}$. The small root correction can be written $L/(h+d)$, which avoids subtracting $d$ from $h$. The resulting right crossing in units of $s$ is $d/(1+r)+L/(h+d)$. The implementation sums two narrow-normal tail areas and the intervening wide-normal area. For a very short interval it integrates the wide density using its midpoint expansion through fourth order. [Patch and regression tests](fix.patch)

All 411 tests in CPython’s statistics suite passed with the draft. The three new regression methods each failed on the original code in both the pure-Python and accelerated-module test configurations. An additional 61 comparisons located the density crossings by high-precision bisection and checked the resulting Gaussian areas, symmetry and the interval [0, 1]. Verification used Linux x86-64 builds. Independent registry review is open. [Baseline tests](evidence/baseline-tests.txt) · [Patched tests](evidence/patched-tests.txt) · [Patched output](evidence/patched-output.txt) · [Control script](verify_controls.py) · [Control output](evidence/controls.txt) · [Replay commands](evidence/commands.md)

## Previous reports

CPython’s original method includes examples verified by numerical integration. PR #12323 later simplified the case of exactly equal variances. The two examples above have unequal variances and run a different branch. [Original issue #80350](https://github.com/python/cpython/issues/80350) · [Original implementation #12149](https://github.com/python/cpython/pull/12149) · [Equal-variance change #12323](https://github.com/python/cpython/pull/12323)

Earlier reporters documented incorrect overlaps for a mean of $1.3\times10^{303}$ and for standard deviations of $10^{150}$ and $2\times10^{150}$. Both issues are closed as “not planned.” The first discussion identifies overflow in intermediate products. The second gives the same equal-mean analytic reference used in the translation check. They establish prior reports of range errors in this routine. The near-equal-width examples above have ordinary means and widths and expose cancellation with finite intermediates. [Large-mean report #140941](https://github.com/python/cpython/issues/140941) · [Large-width report #158758](https://github.com/python/cpython/issues/158758)

The December 4 search covered open and closed CPython issues and PRs, indexed comments, historical BPO material in the migrated issue, cross-repository searches, the module’s commit history and CPython’s release notes. It found no earlier reproducer or development-branch fix for the adjacent-width failure. [Dated search record](evidence/prior-art.json)
