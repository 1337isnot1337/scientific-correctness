# Xarray weighted quantiles overflow while squaring weights

The xarray build from current main at
`3539ba4f15850b2eb4ff5cff2e8ddc11feabf3da` returns a median of
`2.8888888888888884` for `uint8` weights `[12, 20]` and observations
`[1, 3]`. The exact answer is `42/17`. The installed development
version was `10000.dev1+g3539ba4f1` on CPython 3.12 with NumPy 2.5.5.
[Pinned source](https://github.com/pydata/xarray/blob/3539ba4f15850b2eb4ff5cff2e8ddc11feabf3da/xarray/computation/weighted.py#L351-L406) · [Main verification](evidence/current-main.tsv)

## Reproduce

```python
import numpy as np
import xarray as xr

data = xr.DataArray([1, 3], dims="x")
weights = xr.DataArray(np.array([12, 20], dtype=np.uint8), dims="x")
print(data.weighted(weights).quantile(0.5).item())
```

Kish's effective sample size is
`(12 + 20)^2 / (12^2 + 20^2) = 32/17`. At probability `1/2`, the
weighted Type 7 interpolation interval is `[15/64, 49/64]`.
The normalized cumulative weight of the first sample is `3/8`.
The interval therefore assigns coefficients `9/34` and `25/34` to
`1` and `3` respectively, giving `42/17`. With equal positive
weights, the estimator agrees with NumPy's ordinary Type 7
median, which is exactly 2 for these observations.
[Xarray API](https://docs.xarray.dev/en/latest/generated/xarray.computation.weighted.DataArrayWeighted.quantile.html) · [Akinshin's estimator, sections 3 and 6](https://arxiv.org/html/2304.07265v1)

| Weights | Unpatched main | Reference | Patched |
| --- | ---: | ---: | ---: |
| `uint8` `[12, 20]` | 2.8888888888888884 | 42/17 | 2.4705882352941178 |
| `int64` `[12, 20]` | 2.4705882352941178 | 42/17 | 2.4705882352941178 |
| `uint8` `[16, 16]` | NaN | 2 | 2 |
| `uint64` `[2**63, 2**63]` | NaN | 2 | 2 |
| `float64` `[1e-200, 1e-200]` | NaN | 2 | 2 |
| `float64` `[1e308, 1e308]` | NaN | 2 | 2 |

[Reproducer](reproduce.py) · [Unpatched output](evidence/before.txt) · [Patched output](evidence/after.txt)

## Root cause and patch

The quantile routine squares the raw weights before normalizing
them. The square of `uint8(20)` wraps from 400 to 144 silently.
The routine thus uses 288 instead of 544 as the sum of squared
weights. Its raw sums and squares can also overflow or underflow
for 64-bit inputs.

The draft widens integer and narrow floating-point weights and
rescales real weights by a common power of two before summing or
squaring. A common positive scale leaves both the effective
sample size and the normalized weights invariant. The patch
reuses the resulting sum for the interpolation and returns NaN
for zero total weight as documented. [Patch](fix.patch)

## Prior art and verification

Xarray issue #11867 and merged PR #11868 corrected integer
overflow in the dot-product path used by weighted sums and means.
The quantile routine computes its own effective sample size.
A follow-up search on December 4 found open PR #11882, which
promotes and rescales weights in that same quantile helper before
squaring them. It covers the integer and extreme floating-point
cases in this report. The local draft provides an independent
reproduction of the known defect.
[Earlier issue](https://github.com/pydata/xarray/issues/11867) · [Merged arithmetic fix](https://github.com/pydata/xarray/pull/11868) · [Open quantile fix](https://github.com/pydata/xarray/pull/11882/files) · [Original quantile PR](https://github.com/pydata/xarray/pull/6059) · [Original search log](evidence/weighted-quantile-prior-art.txt)

All ten new cases fail on unpatched main and pass with the draft,
covering both NumPy and Dask. In the weighted suite, the baseline
had 531 passes and 72 skips, and the draft had 541 passes and
72 skips. Both runs emitted warnings in existing weighted standard
deviation tests. The patch applies cleanly to the main pin and
passes the repository's pinned Ruff checks.
[Regression failures](evidence/regression-before.txt) · [Baseline suite](evidence/weighted-baseline.txt) · [Patched suite](evidence/weighted-tests.txt)

The draft is local and has received no human review.

A second example records the same failure at different quantiles. [Independent reproduction](independent-reproduction/README.md)

[Review XARRAY-001](https://github.com/1337isnot1337/scientific-correctness/issues?q=is%3Aissue+XARRAY-001+in%3Atitle) · [Default-branch comparison](../../../prior-art/default-branches.md#xarray-001)
