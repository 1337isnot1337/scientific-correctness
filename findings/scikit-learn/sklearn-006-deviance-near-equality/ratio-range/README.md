# A finite Poisson loss can become negative infinity

On scikit-learn 1.9.1 and development revision `5f8d767`, an observation of `1e-300` and a prediction of `1e300` give Poisson loss `-inf` without a warning. The correct float64 result is `2e300`. On two observations this can reverse a model assessment: Poisson D² returns positive infinity despite its upper bound of 1. The same underlying ratio also affects Gamma deviance. [Registry review #54](https://github.com/1337isnot1337/scientific-correctness/issues/54) · [Metric definitions](https://scikit-learn.org/stable/modules/model_evaluation.html#mean-poisson-gamma-and-tweedie-deviances) · [D² API](https://scikit-learn.org/stable/modules/generated/sklearn.metrics.d2_tweedie_score.html)

## Reproduce

```python
from sklearn.metrics import d2_tweedie_score, mean_gamma_deviance, mean_poisson_deviance

print(mean_poisson_deviance([1e-300], [1e300]))
print(mean_gamma_deviance([1e-300], [1e300]))
print(d2_tweedie_score([1e-300, 1.0], [1e300, 1.0], power=1))
```

| Metric | Observed on main and 1.9.1 | Reference rounded to float64 |
| --- | ---: | ---: |
| Mean Poisson deviance | −∞ | 2 × 10³⁰⁰ |
| Mean Gamma deviance | +∞ | 2761.1021115928547 |
| Poisson D² | +∞ | −1.4426950408889635 × 10³⁰⁰ |

For positive observation $y$ and prediction $m$, the half-deviances are $y\log(y/m)-y+m$ for Poisson and $y/m-1-\log(y/m)$ for Gamma. The reference uses Decimal arithmetic at 120 digits on the actual floating-point inputs. In the D² example the mean Poisson loss of the fitted model rounds to $10^{300}$. The constant model predicting the target mean has loss rounding to $\log(2)$. The score is one minus their ratio. [Reproducer](reproduce.py) · [Development output](evidence/baseline-output.txt) · [Release output](evidence/release-output.txt)

## How the result is lost

The implementation forms `y / m` or `m / y` before taking its logarithm. Here one quotient rounds to zero and the other overflows. The logarithm of the mathematical ratio is about ±1381.55, well within float64 range. Reversing the inputs produces a different failure: the Poisson loss should be about $2.7611\times10^{303}$ and the code returns positive infinity. With float32, targets and predictions of `1e-30` and `1e20` already reproduce the problem. The earlier registry patch fixes cancellation near equal inputs and retains the original formula for widely separated inputs. Its output on these examples is recorded separately. [Current source](https://github.com/scikit-learn/scikit-learn/blob/5f8d767e4c65cf91f55486738ddbed226d71c7db/sklearn/metrics/_regression.py#L1378-L1410) · [First draft output](evidence/original-output.txt)

The combined patch forms the smaller positive operand divided by the larger. For a normal ratio it takes the logarithm directly. For a subnormal ratio or one that rounded to zero, it subtracts the logarithms of the original operands. The Poisson expression also subtracts the linear term before multiplying when the multiplication alone could overflow. A zero Poisson observation keeps its exact half-loss of $m$. The patch includes the original near-equality fix and applies directly to clean upstream source. [Combined patch and regression tests](fix.patch)

## Verification and cost

| Implementation on the pinned development wheel | Passed | Failed |
| --- | ---: | ---: |
| Upstream baseline | 105 | 11 |
| Earlier near-equality draft | 111 | 5 |
| Combined draft | 116 | 0 |

Each run included the regression module and matching common-metric cases, with 118 skipped and 5,939 deselected. Five new regression cases cover loss ratios, multiplication close to the largest finite value, and the incorrect D² score. An additional 116 scalar comparisons and eight weighted comparisons passed across float32, float64, NumPy CPU and Array API strict CPU. Eight scalar references genuinely exceed the dtype range and round to positive infinity. [Baseline tests](evidence/baseline-tests.txt) · [Earlier draft tests](evidence/original-tests.txt) · [Combined draft tests](evidence/patched-tests.txt) · [Patched output](evidence/patched-output.txt) · [Controls](verify_controls.py) · [Control results](evidence/controls.txt)

The draft costs more on ordinary inputs. For 100,000 float64 pairs in this CPU run, Poisson loss took 3.21 ms upstream, 9.79 ms with the earlier draft and 19.87 ms with the combined draft. Gamma loss took 2.30, 8.57 and 16.39 ms respectively. This timing is a review consideration. [Timing measurements](evidence/timing.txt) · [Replay commands](evidence/commands.md)

## Earlier work

Searches on December 4, 2026 covered scikit-learn issues, PRs and comments, cross-repository issue searches, the metric file’s commit history, and release notes. PR #28106 added Array API support, and #29549 discussed a related backend test. PR #29258 concerns the negative-power Tweedie family. Issue #35402 concerns zero null deviance on constant targets, whereas the two targets above are distinct and have finite, positive null deviance. The search found no matching scikit-learn report for the large-ratio failures above. [Search log](evidence/prior-art.json) · [Array API PR](https://github.com/scikit-learn/scikit-learn/pull/28106) · [Backend follow-up](https://github.com/scikit-learn/scikit-learn/issues/29549) · [Negative-power PR](https://github.com/scikit-learn/scikit-learn/pull/29258) · [Constant-target report](https://github.com/scikit-learn/scikit-learn/issues/35402)

The numerical problem has prior art outside scikit-learn. R’s Mathlib explicitly handles large Poisson ratios by subtracting logarithms in `bd0` and has a limiting case for a large inverse ratio in `ebd0`. Its source credits Catherine Loader, Morten Welinder and the R Core Team. [R Mathlib source](https://github.com/wch/r-source/blob/7fd1e320e14176c110fbd33331ac11bcf606f82d/src/nmath/bd0.c)
