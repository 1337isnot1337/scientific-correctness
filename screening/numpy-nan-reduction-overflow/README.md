# Known NumPy nanmean and nanmedian overflow cases

Two float16 examples reproduced while screening NumPy's missing-data reductions on December 4, 2026, on a build from [NumPy main c8fa8d8b9a58](https://github.com/numpy/numpy/commit/c8fa8d8b9a58d4286e5d6d8865da6011c46d45cf). Each input is constant, so its mean and median equal the stored value without rounding.

| Call | Current main | Expected |
| --- | --- | --- |
| `nanmean([30000, 30000, 30000])` on a float16 array | inf | 30000 |
| `nanmedian([[40000], [40000]], axis=0)` on a float16 array | `[inf]` | `[40000]` |

The ordinary `mean` and `median` calls returned the finite values in this replay. NumPy #23075 reports the float16 mean overflow, and #22688 reports the axis-dependent median overflow. Both were open on the search date. [Reproducer](reproduce.py) · [Captured output](reproduction.txt) · [Mean issue #23075](https://github.com/numpy/numpy/issues/23075) · [Median issue #22688](https://github.com/numpy/numpy/issues/22688)

## Narrow output buffers

A separate replay uses float64 input and explicit float64 calculation with float16 output. The final answers 30,000 for the means, 40,000 for the variances, and 300 for the standard deviations all fit in float16. Setting a float16 `out` gives infinity in these examples. Passing `out` to the intermediate sum or variance causes that intermediate to be cast before computing the final statistic. NumPy PR #25431 previously documented this behavior for integer `mean` output. These floating-point controls record the related behavior under the mean and variance implementations. [Earlier `out` report and documentation change](https://github.com/numpy/numpy/pull/25431)
