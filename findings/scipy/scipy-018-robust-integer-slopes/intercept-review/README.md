# Robust regression can erase an exactly recoverable intercept

On December 4, 2026, SciPy 1.18.1 and the development branch at `6f9fede` returned a slope of 1 and an intercept of 0 for four integer observations on the line `y = x + 1`. The error affects both Theil–Sen methods and both Siegel methods. The draft here recovers the intercept on three exact lines. Two Siegel cases on noncollinear data still need work. [Development revision](https://github.com/scipy/scipy/commit/6f9fede65849b39db0dc2526a640e44b2fa08e2c) · [Registry review](https://github.com/1337isnot1337/scientific-correctness/issues/75)

```python
import numpy as np
from scipy import stats

x = 10**18 + 128*np.arange(4, dtype=np.int64)
y = x + 1
print(stats.theilslopes(y, x).intercept)   # 0.0
print(stats.siegelslopes(y, x).intercept)  # 0.0
```

A spacing of 128 keeps every timestamp distinct even in binary64. The responses are exact int64 measurements. Converting them to binary64 makes them coincide with the timestamps. A second example has a slope of 1/3. Rounding that slope before multiplying by a timestamp near 10¹⁸ can change the intercept even if the original coordinates survive. The third example consists of just two points. Their exact line intercept is the ratio of an integer determinant of one to the timestamp difference.

| Exact intercept | SciPy 1.18.1 and development | Earlier slope draft | Combined prototype |
| --- | --- | --- | --- |
| 1 on `y = x + 1` | 0, all methods | 0, all methods | 1, all methods |
| 5/3 on `3y = x + 5` | 0, all methods | 0, all methods | 1.6666666666666667, all methods |
| 1/259695496911122585 | 0 for Theil separate and 48 for the other three | −64 for Theil separate and 0 for the other three | 3.850663611399611e−18, all methods |

The example computes the slope and intercept with Python integers and fractions and checks every point against that line before calling SciPy. [Reproducer](reproduce.py) · [Release output](evidence/release.txt) · [Development output](evidence/main.txt) · [Earlier slope draft](evidence/slope-draft.txt) · [Combined prototype](evidence/combined.txt)

## What the estimators compute

Theil–Sen takes the median of the pairwise slopes. With fitted slope `m`, its separate intercept is `median(y) − m × median(x)` and its joint intercept is `median(y − m × x)`. Siegel's hierarchical method takes a median slope for each point, takes the median of those slopes, then uses the median residual for the intercept. Siegel's separate method takes the median pairwise **intercept** for each point, then the median of those medians. On an exact line all four definitions give its intercept. [SciPy definitions and implementation](https://github.com/scipy/scipy/blob/6f9fede65849b39db0dc2526a640e44b2fa08e2c/scipy/stats/_correlation.py) · [Independent implementation with exact fractions](verify.py)

## Patch and open counterexamples

The combined patch applies directly to the recorded upstream commit and incorporates the earlier slope correction. For finite slices with a large integer coordinate, it splits the coordinate into exactly representable pieces before computing a determinant. For example, the intercept of the line through two points is `(xᵢyⱼ − xⱼyᵢ)/(xᵢ − xⱼ)`. Combining contributions of equal place value protects a small numerator even when both products are large. For a reference point `(X, Y)`, the same calculation can recover `Y − X × slope` from the pairwise slopes before rounding the fitted slope. The joint and hierarchical methods use a nearby observed pair to order residuals before evaluating their central observations. The prototype also preserves integer tie groups in masked arrays and handles vector results on array-api-strict. [Combined patch with regression tests](fix.patch) · [Earlier slope-only patch](../fix.patch)

**The remaining error occurs inside median averaging.** Let `N = 10**18`, `x = [N, N+1, N+2]` and `y = [N, N+2, N+2]`. The three pair intercepts are −N, 0 and N+2. The pointwise median for the middle observation is exactly 1. The other pointwise medians lie on opposite sides of it, so Siegel separate must return 1. The combined patch returns 0. For Siegel hierarchical, set `y = x + [1, 0, 1]`. The repeated median slope is exactly 1, the residuals are [1, 0, 1], and the correct intercept is 1. The patch again returns 0.

An exhaustive grid added each offset in {−1, 0, 1} independently to three and four adjacent timestamps. On the unmodified development build all 432 estimates disagreed with rational arithmetic. The combined patch matched 424. The eight misses all involved three observations, four in each Siegel method. The exact reference in this directory can evaluate these small data sets directly. [Grid experiment](evidence/midpoints.py) · [Unmodified results](evidence/midpoints-main.txt) · [Prototype results](evidence/midpoints-draft.txt)

## Verification and cost

All 32 new regression cases failed on the unmodified development build and on the earlier slope-only draft. The combined patch passed those cases. The correlation and legacy masked-statistics modules had 311 passes and 3 skips. The masked slope and intercept selection had 46 passes and 42 skips, including existing linear-regression cases. The shared axis and missing-value wrapper had 2,319 passes and 29 skips. NumPy and array-api-strict ran on CPU. [Test output](evidence/tests.txt) · [Runtime provenance](evidence/runtime.txt) · [Replay instructions](evidence/commands.md)

A separate set of 293 data sets covered translated noisy observations, genuine ties, signed and unsigned extremes, nonrepresentable slopes, floating partners and near-collinear Fibonacci points. All 1,172 intercepts agreed with exact rational references within a relative tolerance of 3 × 10⁻¹³ and zero absolute tolerance. The largest observed relative error was 8.84 × 10⁻¹⁶. Additional controls checked masked outliers, all-masked rows, mixed finite and nonfinite rows, and the earlier slope results. The three- and four-point grid above was a distinct experiment. [Exact calculations](verify.py) · [Intercept checks](evidence/independent.txt) · [Earlier slope controls rerun](evidence/slope-controls.txt)

For 768 observations with large integer coordinates, the earlier slope draft took 39.9 ms for Theil separate, 36.1 ms for Theil joint, 34.1 ms for Siegel separate and 17.8 ms for Siegel hierarchical. The combined patch took 46.1, 84.6, 94.8 and 67.2 ms respectively. These are medians of five single calls per method on one CPU configuration. The extra pairwise arrays and the unresolved midpoint cases make this a research prototype. [Benchmark](evidence/benchmark.py) · [All timings](evidence/timing.txt)

## Earlier upstream work

In 2021, atrevisan21 reported that two definitions of the Theil–Sen intercept give different answers on observations with gaps. The merged contribution by czgdp1807 exposed both choices and documented them. The timestamp example here gives the same exact intercept under both definitions. SciPy 1.8's release notes cite both the earlier issue and the fix. [Issue 14324](https://github.com/scipy/scipy/issues/14324) · [PR 14380](https://github.com/scipy/scipy/pull/14380) · [SciPy 1.8 notes](https://github.com/scipy/scipy/blob/6f9fede65849b39db0dc2526a640e44b2fa08e2c/doc/source/release/1.8.0-notes.rst)

The December 4 search covered open and closed issues and pull requests, comments, commits, five release-note files, and web results. Earlier work fixed subtraction wraparound for uint8 responses and changed the vectorized implementation of both estimators. The recorded searches found no earlier report or merged fix for these exact large-integer intercept examples. [Unsigned-input fix](https://github.com/scipy/scipy/pull/19679) · [Siegel vectorization](https://github.com/scipy/scipy/pull/24283) · [Shared Array API implementation](https://github.com/scipy/scipy/pull/24443) · [Queries, matches and reviewed discussions](evidence/prior-art.json)
