# Scikit-learn turns a unique weighted median into a tie

Two absolute prediction errors, 0 and 8, have relative weights 3 to 1. Their weighted median is 0. On the December 4, 2026 scikit-learn development tip, multiplying both weights by the same power of two changes the reported median absolute error from **0 to 4**. The constant-zero predictor also receives a D² score of **0.5** even though it is exactly the optimal constant baseline. [Tested scikit-learn commit](https://github.com/scikit-learn/scikit-learn/commit/5f8d767e4c65cf91f55486738ddbed226d71c7db) · [Registry review](https://github.com/1337isnot1337/scientific-correctness/issues/59)

```python
from sklearn.metrics import d2_absolute_error_score, median_absolute_error

for weights in ([3., 1.], [3 * 2.**-54, 2.**-54]):
    print(median_absolute_error([0., 0.], [0., 8.], sample_weight=weights))
    print(d2_absolute_error_score([0., 8.], [0., 0.], sample_weight=weights))
```

| Observable | Weights (3, 1) | Same weights × 2⁻⁵⁴ | Exact |
| --- | ---: | ---: | ---: |
| Median absolute error | 0 | 4 | 0 |
| D² absolute-error score of constant zero | 0 | 0.5 | 0 |
| 0th, 25th, 50th, 75th and 100th percentiles fitted by `QuantileTransformer` | 0, 0, 0, 4, 8 | 4, 4, 4, 4, 8 | 0, 0, 0, 4, 8 |

Three quarters of the mass lies at zero. At the 75th percentile the cumulative mass is exactly on a jump, so the specified averaged-inverted-CDF rule averages 0 and 8 there. At the 50th percentile the target is strictly inside the mass at zero. For D² the weighted mean absolute loss of the constant-zero predictor is 2. The correct baseline loss is also 2, giving `1 − 2/2 = 0`. An incorrect constant baseline of 4 gives `1 − 2/4 = 0.5`. A second example uses float32 weights that sum to exactly 1 and put just over half the mass at zero. It also returns a median of 4. [Public metric](https://scikit-learn.org/stable/modules/generated/sklearn.metrics.median_absolute_error.html) · [Quantile rule](https://github.com/scikit-learn/scikit-learn/blob/5f8d767e4c65cf91f55486738ddbed226d71c7db/sklearn/utils/stats.py#L41-L69) · [Exact rational reproducer](reproduce.py) · [Baseline output](evidence/baseline-output.txt)

## Cause and draft fix

The implementation compares a gap in **units of sample weight** with machine epsilon, a fixed number. In the scaled example, the target mass at 50% is 2 × 2⁻⁵⁴ and the first cumulative mass is 3 × 2⁻⁵⁴. Their strictly positive difference is smaller than float64 epsilon, 2⁻⁵². Both cumulative masses and their difference are exactly representable. The same comparison occurs in the optimized routine for histogram gradient boosting. [General implementation](https://github.com/scikit-learn/scikit-learn/blob/5f8d767e4c65cf91f55486738ddbed226d71c7db/sklearn/utils/stats.py#L195-L238) · [Sorted implementation](https://github.com/scikit-learn/scikit-learn/blob/5f8d767e4c65cf91f55486738ddbed226d71c7db/sklearn/utils/stats.py#L247-L272)

The draft distinguishes a positive gap from equality in both implementations. When converting a percentile such as 7% or 29% to a target mass rounds just off an actual jump, it also compares the probabilities of the adjacent jumps with the requested probability. This preserves a genuine midpoint and handles a lower endpoint with a tiny positive weight. Accuracy still depends on the representability of the accumulated masses and comparisons. [Patch and regression tests](fix.patch) · [Patched public results](evidence/patched-output.txt)

## Prior work

Lucy Liu explicitly proposed weight-scale invariance and showed a violation for a multiplier of 0.3. The cumulative sum and target rounded differently around an intended tie. The earlier review of weighted median absolute error also identifies cumulative rounding moving the search to a neighboring index. Those reports establish prior art for the symptom. The exact binary example here isolates a separate cause in the absolute epsilon comparison. I found no direct report of that mechanism in the recorded searches. The later zero-weight and NaN fixes address other boundaries. [Invariance discussion](https://github.com/scikit-learn/scikit-learn/pull/31775#issuecomment-3265736054) · [Earlier numerical example](https://github.com/scikit-learn/scikit-learn/pull/31775#issuecomment-3288112176) · [Earlier review](https://github.com/scikit-learn/scikit-learn/pull/30787#discussion_r2115155238) · [Zero-weight fix](https://github.com/scikit-learn/scikit-learn/pull/33127) · [NaN fix](https://github.com/scikit-learn/scikit-learn/pull/34959) · [Dated searches and inspected threads](evidence/prior-art.json)

## Validation

The public examples ran on scikit-learn 1.10.dev0, CPython 3.12.15, NumPy 2.5.5 and SciPy 2.0.0.dev0 on Linux x86-64. The two tested installations used the same native wheel and differed only in the proposed implementation. Across five test modules the baseline had six failures, all added regressions. The patched build passed 843 tests with 314 skips. Independent review is open. [Test commands and results](evidence/commands.md) · [Exact-reference controls](verify-controls.py) · [Control output](evidence/controls.txt)

The draft incurs an extra search to distinguish rounded targets from genuine jumps. On 1,024 observations, the median of five timing samples rose from 80 to 107 microseconds for one weighted median, and from 16 to 32 microseconds for 101 sorted quantiles. [Timing samples](evidence/timings.txt) · [Timing script](verify-timing.py)
