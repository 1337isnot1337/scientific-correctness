# Excluded values can change scikit-learn’s missing-data distances and KNN imputation

`nan_euclidean_distances([[1, 1e8]], [[2, NaN]], squared=True)` returns `0` in float64. Only the first feature overlaps, so the exact squared distance is `2 × (1 − 2)² = 2`. The same effect can change which donor `KNNImputer` selects. [Distance documentation](https://scikit-learn.org/dev/modules/generated/sklearn.metrics.pairwise.nan_euclidean_distances.html) · [Registry review](https://github.com/1337isnot1337/scientific-correctness/issues/63)

## Reproduction and reference

Run `python reproduce.py` with the pinned development build. The reference subtracts the jointly observed values as exact rationals, sums the squares, and multiplies by the ratio of all features to jointly observed features. In the imputer example the query is `[2, NaN, NaN]` and the donors are `[4, 1e10, 10]` and `[1, NaN, 20]`. Their exact squared distances are `12` and `3`, so the one-neighbor imputation for the third feature is `20`. The baseline imputes `10`. Replacing `1e10` by zero changes the reported imputation to `20`, even though that feature has no overlap with the query. [KNNImputer documentation](https://scikit-learn.org/dev/modules/generated/sklearn.impute.KNNImputer.html) · [Exact-reference script](reproduce.py) · [Baseline output](evidence/baseline.txt) · [Patched output](evidence/patched.txt)

| Distance dtype | Value excluded from the comparison | Baseline squared distance | Exact squared distance |
| --- | ---: | ---: | ---: |
| float32 | 0 | 2 | 2 |
| float32 | `1e4` | 0 | 2 |
| float32 | `1e20` | `NaN` | 2 |
| float64 | 0 | 2 | 2 |
| float64 | `1e8` | 0 | 2 |
| float64 | `1e155` | `NaN` | 2 |

## Cause and draft patch

The implementation computes a dense squared distance with zeros in the missing coordinates, then subtracts the squared contributions from features absent on one side. An excluded feature's square can dominate the intermediate distance, which is rounded before subtraction. An extreme finite excluded value can also overflow on squaring and produce `inf - inf`.

The draft retains the existing dot-product computation and flags nonfinite results or squared distances below the sum of the two squared row norms multiplied by the square root of machine epsilon. It recomputes flagged entries from their jointly observed coordinates with `hypot`. The result uses the existing output dtype and `NaN` convention for pairs without overlap. The cutoff targets loss of significant digits from subtracting large terms. [Draft patch and regressions](fix.patch)

## Development verification

The baseline and draft were tested on scikit-learn `1.10.dev0` built at `5f8d767e4c65cf91f55486738ddbed226d71c7db`, the `main` tip checked on 2026-12-04. The two installations used the same CPU wheel. The pairwise-distance and KNN imputer implementation files in the baseline matched the pinned source byte for byte. The draft replaced the pure-Python distance module. [Upstream revision](https://github.com/scikit-learn/scikit-learn/commit/5f8d767e4c65cf91f55486738ddbed226d71c7db) · [Commands](evidence/commands.md)

Six new regressions failed on the baseline and passed with the draft. The full pairwise-distance and KNN imputer test selection reported 337 passes, 302 skips, and two expected failures. Another 1,728 comparisons matched direct calculations for float32 and float64, both missing-value conventions, squared and unsquared distances, and pairs without overlap. [Baseline failures](evidence/baseline-tests.txt) · [Baseline existing tests](evidence/baseline-suite.txt) · [Patched tests](evidence/patched-tests.txt) · [Control script](verify_controls.py) · [Control output](evidence/controls.txt)

The safeguard adds work to the dense calculation. In an alternating single-thread benchmark with 2,000 by 1,500 pairs and 15% missing entries, median CPU time grew by about 14% for float32 and 39% for float64 at 20 features, and by about 6% and 2% respectively at 200 features. These measurements cover the synthetic benchmark inputs. [Benchmark script](evidence/benchmark.py) · [Captured timings](evidence/timing.txt)

## Prior work

PR #15683 documented roundoff when removing excluded terms and clipped negative distances for a true distance of zero. Issue #32848 and PRs #32874 and #33359 discuss one-matrix symmetry. Averaging opposite entries does not recover a positive distance when both entries have rounded to zero. Tracker and web searches on 2026-12-04 also covered overflow, cancellation, large values, and effects in `KNNImputer`. I found no earlier report or fix that recovers the positive distances or the wrongly selected donors shown here. [Clipping PR](https://github.com/scikit-learn/scikit-learn/pull/15683) · [Symmetry issue](https://github.com/scikit-learn/scikit-learn/issues/32848) · [Open symmetry PR](https://github.com/scikit-learn/scikit-learn/pull/32874) · [Closed symmetry PR](https://github.com/scikit-learn/scikit-learn/pull/33359)

This draft patch includes code written with the assistance of AI. Independent human review is pending.
