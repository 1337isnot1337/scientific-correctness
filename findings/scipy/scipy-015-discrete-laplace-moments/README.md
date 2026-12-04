# SciPy’s discrete Laplace distribution can return impossible excess kurtosis

At shape `a=180`, `scipy.stats.dlaplace.stats(180., moments="k")` returns **−3**. The correct excess kurtosis is about **7.446921 × 10⁷⁷**. At `a=400`, SciPy also returns zero variance even though the correct variance is a normal, representable float64. Tested December 4, 2026 at SciPy main `9ab5b97` (`2.0.0.dev0+git20261204.9ab5b97`), with CPython 3.14.10 and NumPy `2.7.0.dev0+git20261204.f14ff1a` on Linux CPU. [Tested source](https://github.com/scipy/scipy/blob/9ab5b97f7ac7fa68a509d511010999a590abf2ef/scipy/stats/_discrete_distns.py#L1537-L1541)

```python
from scipy.stats import dlaplace

print(dlaplace.stats(180., moments="k"))   # -3.0
print(dlaplace.stats(400., moments="vk"))  # (0.0, nan)
```

| Shape | Main variance | Reference variance | Main excess kurtosis | Reference excess kurtosis |
| ---: | ---: | ---: | ---: | ---: |
| 10⁻¹⁷ | ∞ | 2.0 × 10³⁴ | NaN | 3.0 |
| 180 | 1.34284 × 10⁻⁷⁸ | 1.34284 × 10⁻⁷⁸ | −3 | 7.44692 × 10⁷⁷ |
| 400 | 0 | 3.83034 × 10⁻¹⁷⁴ | NaN | 2.61073 × 10¹⁷³ |
| 710 | NaN | 8.95257 × 10⁻³⁰⁹ | NaN | 1.11700 × 10³⁰⁸ |

The reference column is rounded for display. The patch agrees with the high-precision results at each listed shape. The reproducer also includes shapes where variance is subnormal and excess kurtosis exceeds the float64 range. [Reproducer](reproduce.py) · [Main output and warnings](evidence/baseline-output.txt) · [Patched output](evidence/patched-output.txt)

## Reference and cause

Write `q = exp(−a)`. The mass at integer `j` is `(1−q)/(1+q) × q^|j|`. The distribution is symmetric, so the mean is zero. Summing the terms for opposite values of `j` gives variance `2q/(1−q)²` and fourth central moment `2q(1+10q+q²)/(1−q)⁴`. Dividing the fourth moment by the squared variance and subtracting three gives **2 + cosh(a)**. In particular, the excess kurtosis is always at least three. [SciPy probability mass function](https://docs.scipy.org/doc/scipy/reference/generated/scipy.stats.dlaplace.html) · [Inusah and Kozubowski, *A discrete analogue of the Laplace distribution*](https://www.sciencedirect.com/science/article/abs/pii/S0378375804003519)

SciPy evaluates powers of `exp(a)` and obtains kurtosis by dividing separately computed moments. At small shapes `exp(a)−1` can round to zero. At large shapes intermediate powers overflow or the squared variance underflows. The patch calculates excess kurtosis directly and uses `t = exp(−a/2) / (−expm1(−a))` for variance. Evaluating `(2t)t` retains representable subnormal variances. The patch also promotes small integer and floating input dtypes before exponentiation. [Implementation and tests](fix.patch)

The tutorial’s raw-moment equation is missing the PMF normalizer `tanh(a/2)`. For `a = log(2)`, the sum of `j²/2ʲ` over positive integers is 6. Doubling gives 12, and multiplying by the normalizer ⅓ gives the correct second moment, 4. The patch restores this factor and states that the equation applies to positive integer orders. [Original tutorial equation](https://github.com/scipy/scipy/blob/9ab5b97f7ac7fa68a509d511010999a590abf2ef/doc/source/tutorial/stats/discrete_dlaplace.rst#L19-L25)

## Verification

All five new shape cases failed before the patch. With the patch, the discrete Laplace test class and the full discrete-distribution and discrete-basic test modules recorded **506 passes**. A separate check compared variance and excess kurtosis at 470 shapes with 520-digit arithmetic. At 340 of those shapes it also summed the probability masses directly at 100-digit precision. The checks cover vector inputs, frozen distributions, location shifts, integer and floating dtypes and the float64 range boundaries. The revised tutorial page built with Sphinx warnings treated as errors. [Baseline tests](evidence/baseline-tests.txt) · [Patched tests](evidence/patched-tests.txt) · [Reference checker](verify_controls.py) · [Reference output](evidence/controls.txt) · [Replay commands](evidence/commands.md)

## Upstream status

SciPy’s historical distribution audit recorded failed variance and kurtosis comparisons. Evgeni Burovski’s 2013 PR #2562 restored the normalization in the implementation, checked against a probability sum at shape 1 and added an analytic check at `log(2)`. Its review explicitly discussed the missing normalizer in the old code. Those are direct precedents for the mathematics. The current source contains that fix, and its evaluation of the corrected expression still produces the range failures above. [Historical report #1272](https://github.com/scipy/scipy/issues/1272) · [2013 implementation and tests](https://github.com/scipy/scipy/pull/2562) · [Normalization discussion](https://github.com/scipy/scipy/pull/2562#issuecomment-19410520)

The December 4 search covered open and closed issues and pull requests, indexed comments, inline reviews, commit history and release notes. I found no direct upstream report or fix for these extreme-shape variance and kurtosis failures or for the missing factor in the current tutorial equation. The 2020 change to the distribution concerned random sampling. Independent review is open in the registry. [Search record](evidence/prior-art.json) · [Sampling PR #11069](https://github.com/scipy/scipy/pull/11069) · [Review #68](https://github.com/1337isnot1337/scientific-correctness/issues/68)
