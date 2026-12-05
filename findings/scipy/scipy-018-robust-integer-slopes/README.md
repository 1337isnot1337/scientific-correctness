# A timestamp offset changes the Theil–Sen and Siegel slope estimates

Four observations lie exactly on a line of slope 7. Adding the same integer to each timestamp changes both slope estimates to 3.5 in SciPy 1.18.1 and development commit `6f9fede`. With an offset of 10¹⁸, both estimates become undefined. A nanosecond timestamp can have this magnitude while consecutive ticks still differ by one. [Tested revision](https://github.com/scipy/scipy/commit/6f9fede65849b39db0dc2526a640e44b2fa08e2c) · [Registry review](https://github.com/1337isnot1337/scientific-correctness/issues/75)

## Reproduce

```python
import numpy as np
from scipy import stats

ticks = np.arange(4, dtype=np.int64)
y = 7 * ticks
x = 2**53 + ticks
print(stats.theilslopes(y, x).slope)   # 3.5
print(stats.siegelslopes(y, x).slope)  # 3.5
```

For any two different indices, the change in the response is seven times the change in the timestamp. Each of the six slopes is exactly 7. The Theil–Sen estimator takes their median. The Siegel estimator takes a median of pointwise medians. Every order statistic is 7, including both endpoints of the Theil–Sen slope interval. [Theil–Sen definition](https://docs.scipy.org/doc/scipy/reference/generated/scipy.stats.theilslopes.html) · [Siegel definition](https://docs.scipy.org/doc/scipy/reference/generated/scipy.stats.siegelslopes.html)

| Offset added to timestamps | Offset added to responses | Reported Theil–Sen slope | Reported 95% slope interval | Reported Siegel slope |
| ---: | ---: | ---: | ---: | ---: |
| 0 | 0 | 7 | [7, 7] | 7 |
| 2⁵³ | 0 | 3.5 | [3.5, 7] | 3.5 |
| 10¹⁸ | 0 | NaN | [NaN, NaN] | NaN |
| 0 | 10¹⁸ | 0 | [0, 0] | 0 |

The release wheel and the native development build gave the same values. With integer timestamps and floating-point responses rising by 0.5 per tick, both estimators gave 0.25 at the 2⁵³ timestamp offset. With one masked observation, the legacy `scipy.stats.mstats` functions also gave 5.25 for an exact slope of 7. [Runnable example and rational reference](reproduce.py) · [Release output](evidence/release.txt) · [Development output](evidence/main.txt)

## Cause and draft patch

The shared robust-regression implementation converts coordinates to floating point before it subtracts pairs or counts ties. At 2⁵³ the four integer offsets 0, 1, 2, 3 round to 0, 0, 2, 4 relative to the initial timestamp. A real pair is discarded as a tie and other pairs acquire incorrect slopes. The common input wrapper can already have rounded the timestamps when the response is a floating-point array. [Pairwise differences](https://github.com/scipy/scipy/blob/6f9fede65849b39db0dc2526a640e44b2fa08e2c/scipy/stats/_correlation.py#L625-L647) · [Tie corrections](https://github.com/scipy/scipy/blob/6f9fede65849b39db0dc2526a640e44b2fa08e2c/scipy/stats/_correlation.py#L700-L719) · [Input conversion](https://github.com/scipy/scipy/blob/6f9fede65849b39db0dc2526a640e44b2fa08e2c/scipy/stats/_axis_nan_policy.py#L524-L533)

The draft preserves each coordinate array’s dtype through pairing, missing-value handling, and counting ties. To form a float64 difference between 64-bit integers, it splits each coordinate into high and low 32-bit parts. The difference of each part is exact in float64, and only the final sum rounds. A separate path covers narrower result dtypes and differences wider than signed int64. The legacy masked estimators use the corrected arithmetic on large integers. [Draft patch with regression tests](fix.patch) · [Patched output](evidence/patched.txt)

The draft addresses **slopes and slope confidence limits**. A separate calculation of the **intercept** still loses precision. On the exact line `y = x + 1`, with timestamps `10**18 + [0, 128, 256, 384]`, all four intercept methods return 0 on both builds even though the slope is 1. This remains open for review. [Example](evidence/intercepts.py) · [Before](evidence/main-intercepts.txt) · [After](evidence/patched-intercepts.txt)

## Verification

All 14 new test cases failed on the unmodified development build. The patched correlation and legacy masked-statistics test modules had 283 passes and three skips across the configured environments. The shared axis and missing-value wrapper had 2,319 passes and 29 skips. A separate check compared 672 public slope estimates and confidence limits with rational arithmetic, then matched 157,600 pairwise differences to independently rounded Python-integer gaps. It includes signed and unsigned extremes, genuine ties, shuffled samples, masked outliers, and mixed integer timestamps and floating responses. [Regression failures](evidence/regressions-before.txt) · [Estimator tests](evidence/estimator-suites.txt) · [Masked array tests](evidence/masked-suite.txt) · [Shared axis and missing-value tests](evidence/axis-suite.txt) · [Independent calculation](verify.py) · [Independent results](evidence/independent.txt) · [Replay instructions](evidence/commands.md)

## Upstream history

In 2023, korypostma reported wrong slopes for unsigned 8-bit responses. Subtraction in that small unsigned type wrapped. Matt Haberland fixed it by converting responses to floating point, matching how SciPy already handled timestamps supplied as `x`. All uint8 values are exactly representable in float64. That fix and its regression test are relevant prior work. [Original issue](https://github.com/scipy/scipy/issues/19678) · [Merged fix](https://github.com/scipy/scipy/pull/19679) · [SciPy 1.13 release notes](https://github.com/scipy/scipy/blob/6f9fede65849b39db0dc2526a640e44b2fa08e2c/doc/source/release/1.13.0-notes.rst)

The December 4, 2026 search covered open and closed issues and pull requests, discussions and review comments, commit history, release notes, and web results. I found earlier vectorization and Array API changes and a general discussion of dtype policy. I found no earlier report or fix specifically addressing the loss of distinct, large integer coordinates in either estimator. [Theil–Sen vectorization](https://github.com/scipy/scipy/pull/23830) · [Siegel vectorization](https://github.com/scipy/scipy/pull/24283) · [Shared Array API implementation](https://github.com/scipy/scipy/pull/24443) · [Dtype policy discussion](https://github.com/scipy/scipy/issues/14651) · [Dated search record](evidence/prior-art.json)

## Follow-up on intercepts

All four intercept methods returned 0 for exact intercepts of 1 and 5/3 on SciPy 1.18.1 and development commit `6f9fede`. A subsequent prototype recovers those intercepts. A three-point grid still exposes cancellation in both Siegel methods. The follow-up includes the exact references, earlier upstream discussion, test results, and timings. [Intercept investigation](intercept-review/README.md)
