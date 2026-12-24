# scikit-learn loses Poisson and Gamma deviance near equal predictions

Reproduced on current scikit-learn main [5f8d767e4c65](https://github.com/scikit-learn/scikit-learn/commit/5f8d767e4c65cf91f55486738ddbed226d71c7db), version `1.10.dev0`, checked December 4, 2026 (America/Chicago). The Python sources came from the current checkout and the compiled extensions came from the scientific Python development wheel. [Source verification](evidence/source-check.txt)

## Reproduction

Run `python reproduce.py`. For the single-observation examples, the observation is exactly 1 and the prediction is exactly `1 + 2**-30` in binary64. The reference evaluates the documented deviance formulas with 80-digit decimal arithmetic on the exact stored input values. For the D² examples, the observed targets are `[1 - 2**-30, 1 + 2**-30]` and the predicted values are swapped. The constant-model deviance is positive and the deviance ratio is about 4. [Documented formulas](https://scikit-learn.org/dev/modules/model_evaluation.html#mean-tweedie-deviance)

| Metric | Current main | Reference and patched, rounded |
| --- | ---: | ---: |
| Mean Poisson deviance | 0 | `8.6736173745e-19` |
| Mean Gamma deviance | 0 | `8.6736173691e-19` |
| D² at power 1 | `ZeroDivisionError` | −3 |
| D² at power 2 | `ZeroDivisionError` | −3 |

The same failure occurs in float32 at a larger exact offset, `2**-18`. [Current output](evidence/repro-head.txt) · [Patched output](evidence/repro-patched.txt)

## Cause and patch

The direct expressions cancel their first-order terms near equality. The true deviance is second order in the prediction error, so rounding can erase it. This also removes the denominator of `d2_tweedie_score()` when the targets vary only slightly around their mean. [Current formulas](https://github.com/scikit-learn/scikit-learn/blob/5f8d767e4c65cf91f55486738ddbed226d71c7db/sklearn/metrics/_regression.py#L1378-L1410)

[fix.patch](fix.patch) forms the relative difference before taking the ratio. For observations within one eighth of the prediction, it uses the odd-power expansion of the log ratio at `v = (y - prediction) / (y + prediction)`. Factoring out the linear term lets the computation start with the second-order contribution. At the branch boundary, `|v| ≤ 1/15`, so the expansion through `v**13` is sufficient for binary64. The same calculation serves the Poisson and Gamma branches, including the D² wrappers. [Stable Poisson deviance reference](https://cloud.r-project.org/web/packages/DPQ/vignettes/log1pmx-etc.pdf)

The six new tests failed on current main. The patched metrics suite recorded 4,140 passes, 4,227 skips, and two expected failures. An additional 2,020 comparisons against the high-precision reference passed across NumPy and Array API Strict, including both sides of the branch boundary, weighted means, and zero Poisson observations. [Baseline failures](evidence/test-head.txt) · [Patched suite](evidence/test-patched.txt) · [Reference checks](check_deviance.py) · [Check results](evidence/precision-check.txt)

The draft uses extra array operations. In a single-host NumPy timing at 100,000 close pairs, the best measured call time increased from about 2.0 to 4.8 ms for Poisson and from 1.2 to 4.3 ms for Gamma. [Timing output](evidence/timing-sample.txt)

## Upstream status

Searches covered open and closed issues, PRs, indexed comments, public web results, and the current changelog. I found no matching report or fix for near-equality cancellation in these metric functions. The closest reviews covered rounding in the tree split criterion and Array API support for the public scoring functions. [Search record](evidence/upstream-check.txt) · [Tree criterion PR #18737](https://github.com/scikit-learn/scikit-learn/pull/18737) · [Array API PR #28106](https://github.com/scikit-learn/scikit-learn/pull/28106)

The local draft includes AI-assisted code. Human review is pending.

## Follow-up on widely separated inputs

The same metrics also lose finite logarithms when a target-to-prediction ratio overflows or rounds to zero. This can give positive infinity for Poisson D² on a poor fit. The follow-up reproduces the error on the latest release and main, tests the original draft, and includes a combined patch and its measured CPU cost. [Ratio-range report](ratio-range/README.md)

## Registry review

An independent review on December 23, 2026 confirmed the finding. [Review record](../../../archive/review-2026-12-23/README.md) · [Review #54](https://github.com/1337isnot1337/scientific-correctness/issues/54)
