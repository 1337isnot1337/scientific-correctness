# Matthews correlation returns zero for perfect and inverted predictions with a rare class

On scikit-learn 1.10.dev0, two correct predictions give a Matthews correlation coefficient (MCC) of 0 when the two observations have weights 1 and `2**-54`. Inverting both predictions also gives 0. The two correct scores are +1 and −1. Both classes have strictly positive weight, so the coefficient is defined.

**Previously reported mechanism.** On July 7, 2026, Fazel94 identified cancellation in the MCC variance calculation and estimated its error for imbalanced float32 data. This record adds a two-observation float64 reproduction, an independent reference and a draft correction. The development branch still used the subtraction on December 4 at `5f8d767e4c65cf91f55486738ddbed226d71c7db`. [Earlier upstream analysis](https://github.com/scikit-learn/scikit-learn/pull/34423#discussion_r3535531993) · [Pinned source](https://github.com/scikit-learn/scikit-learn/blob/5f8d767e4c65cf91f55486738ddbed226d71c7db/sklearn/metrics/_classification.py#L1320-L1347) · [Source verification](evidence/source-verification.txt)

## Reproduction and scientific reference

```python
from sklearn.metrics import matthews_corrcoef

for predictions in ([0, 1], [1, 0]):
    print(matthews_corrcoef([0, 1], predictions, sample_weight=[1., 2.**-54]))
# 0.0
# 0.0
```

In the binary formula, let the rare weight be $r>0$. For perfect predictions the numerator is $1\cdot r$ and the denominator is $\sqrt{1\cdot r\cdot 1\cdot r}=r$. For inverted predictions the numerator is $-r$ with the same denominator. The result is independent of the size of the positive weights. [Documented binary and multiclass definitions](https://scikit-learn.org/stable/modules/model_evaluation.html#matthews-corrcoef)

| Input | Upstream | Reference | Draft patch |
| --- | ---: | ---: | ---: |
| Two correct predictions, weights 1 and 2⁻⁵⁴ | 0 | +1 | 0.9999999999999998 |
| Two inverted predictions, same weights | 0 | −1 | −0.9999999999999998 |
| One error among three observations, weights 1, 2⁻⁵⁴, 2⁻⁵⁴ | 0 | 0.7071067811865475 | 0.7071067811865475 |
| Same labels, weights 1, 10⁻¹⁵, 10⁻¹⁵ | 0.75 | 0.7071067811865471 | 0.7071067811865472 |
| Two rare classes exchanged, weights 1, 2⁻⁵⁴, 2⁻⁵⁴ | 0 | 0.49999999999999994 | 0.5 |
| Constant prediction, both true classes present | 0 | 0 under the API convention | 0 |

The reference centers the one-hot class indicators using weighted rational means, then sums the covariance and both variances over observations and classes. All arithmetic through the squared coefficient is exact. It evaluates the final square root at 80 decimal digits. [Reproducer and reference](reproduce.py) · [Baseline output](evidence/baseline-output.txt) · [Patched output](evidence/patched-output.txt)

## Cause and draft patch

For class totals $m_k$ and total weight $s$, the implementation calculates each variance factor as $s^2-\sum_k m_k^2$. In the binary example, adding $2^{-54}$ to 1 rounds to 1 in float64. Both terms in the subtraction round to the same value. The function interprets the computed zero variance as a constant classification and returns 0.

The draft writes the variance as $\sum_k m_k\sum_{j\ne k}m_j$. Prefix and suffix sums count observations in all the other classes directly. For each covariance term, write $d$ for the diagonal count, $b$ for the larger of the true and predicted marginals, and $a$ for the smaller. The usual contribution $sd-ab$ equals $d(s-b)-b(a-d)$. Both differences in the latter expression are available as independent counts. The draft sums other classes to obtain $s-b$ and sums off-diagonal errors to obtain $a-d$. It decides which marginal is larger by comparing the row and column error sums, because two nearly equal totals can round to the same value. This keeps the rare-class information through the division. [Draft patch and regression tests](fix.patch)

All three covariance sums use the same positive scale. The draft rescales observation weights before forming the confusion matrix when their range permits it, and takes square roots of the two variance magnitudes before multiplying them. With four equal weights of `1e308`, two of which share a cell, the patched calculation recovers the reference score of $1/\sqrt{3}$.

One combined extreme remains. With true labels `[0,0,0,1,2]`, predictions `[0,0,1,1,2]`, and weights `[1e308,1e308,1e308,1e308,2**-1074]`, both versions return NaN. Dividing every weight by the largest would erase the last class, and retaining the original scale overflows the accumulation. The reference rounds to 0.5773502691896257. [Boundary reproducer](limits.py) · [Boundary output](evidence/limits.txt)

## Verification and review

All six regression cases fail on the original file and pass with the patch. On the patched build the full classification module passed 260 tests with 30 skips. The unmodified module passed 254 with the same skips. The common metric tests selected for MCC passed 30 with 31 skips. The test environment used CPython 3.12.15, NumPy 2.5.5 and SciPy 1.18.1. [Commands](evidence/commands.md) · [Baseline regressions](evidence/baseline-regressions.txt) · [Patched regressions](evidence/patched-regressions.txt) · [Baseline module](evidence/baseline-suite.txt) · [Patched module](evidence/patched-suite.txt) · [Common tests](evidence/common-tests.txt)

NumPy and Array API Strict each passed 269 additional comparisons against the exact reference, including all 80 nonzero two-by-two tables made from counts 0, 2⁻⁵⁴ and 1. The maximum absolute error was 2.23 × 10⁻¹⁶ or less on both. A PyTorch CPU backend passed six comparisons. On JAX both versions stopped during scikit-learn label encoding before reaching the coefficient. The draft also forms an additional off-diagonal matrix proportional to the number of classes squared. [Control script](verify-controls.py) · [Reference results](evidence/controls.txt) · [Backend checks](backend-controls.py) · [Backend output](evidence/backend-controls.txt)

**Audit, December 4, 2026.** The draft originally chose the larger marginal by comparing the rounded totals. When the true and predicted totals of a class rounded to the same value, its covariance term cancelled. Weights `[2, 2**40, 1.5 * 2**301]` with labels `[0, 1, 2]` and predictions `[1, 2, 2]` gave 6.74370e-7 against the exact 6.74350e-7. Upstream returns 0. Comparing the error sums removes the cancellation. A seventh regression covers this case and fails both upstream and with the earlier draft. Across 2,965 random tables with up to four classes and weights from 2⁻³⁰¹ to 3 × 2³⁰⁰, the largest absolute error fell from 6.7 × 10⁻¹¹ to 3.3 × 10⁻¹⁶. The script's 269 comparisons per backend still had a maximum error of 2.2 × 10⁻¹⁶. [Audit record](../../../archive/audit-2026-12-04/README.md#sklearn-005)

## Prior art and upstream status

The July review comment analyzes the same subtraction as a function of the majority-to-minority ratio. The merged Array API change retained that subtraction in the widest supported float dtype. Earlier issues #2806 and #9622 concerned overflow of integer arithmetic on large sample counts. The 0.19.1 release notes credit Sam Steingold for the float conversion. Issue #25258 concerns an actually constant class, for which the denominator is zero even in exact arithmetic. [Fazel94’s cancellation analysis](https://github.com/scikit-learn/scikit-learn/pull/34423#discussion_r3535531993) · [Integer overflow report](https://github.com/scikit-learn/scikit-learn/issues/9622) · [Earlier binary report](https://github.com/scikit-learn/scikit-learn/issues/2806) · [Release note](https://github.com/scikit-learn/scikit-learn/blob/5f8d767e4c65cf91f55486738ddbed226d71c7db/doc/whats_new/v0.19.rst#L65-L72) · [Single-class discussion](https://github.com/scikit-learn/scikit-learn/issues/25258)

The December 4 search covered issue and PR titles, bodies and comments, relevant code-review threads, release notes, and downstream reports. TorchMetrics PR #3371 also distinguishes a numerical zero denominator from a genuinely constant class in its low-precision tests. I found no merged scikit-learn correction for the cancellation on the tested revision. Independent scientific and patch reviews are open in the registry. [TorchMetrics PR](https://github.com/Lightning-AI/torchmetrics/pull/3371) · [Dated searches](evidence/prior-art.json) · [Registry review #41](https://github.com/1337isnot1337/scientific-correctness/issues/41)
