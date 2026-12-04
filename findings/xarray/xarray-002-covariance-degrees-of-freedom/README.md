# xarray covariance can return a negative variance with too few observations

`xarray.cov(a, a, ddof=3)` can return a negative variance where fewer than three values are present and infinity where exactly three are present. This occurs when differing amounts of missing data leave some sites with too few observations for the requested degrees-of-freedom correction.

## Reproduction and reference

Run `python reproduce.py` with xarray and NumPy installed. The three sites contain two, three, and four usable observations. The centered sums of squares are `0.5`, `2`, and `5`. The covariance divisor `N - ddof` is `-1`, `0`, and `1`. The first two sites have undefined covariance. NumPy’s masked covariance masks them and returns `5` for the third site. [Development API documentation](https://docs.xarray.dev/en/latest/generated/xarray.cov.html)

| Site | Observations | Actual autocovariance | Expected autocovariance |
| --- | ---: | ---: | ---: |
| First | 2 | `-0.5` | `NaN` |
| Second | 3 | `inf` | `NaN` |
| Third | 4 | `5.0` | `5.0` |

## Root cause and patch

`_cov_corr` computes the mean cross-product and then multiplies by `N / (N - ddof)`. When the denominator is nonpositive, it applies the ratio anyway. The patch masks those denominators before dividing and documents the `N - ddof` behavior. The regression uses a single array containing insufficient, zero, and positive degrees of freedom. It runs with NumPy and with chunked Dask arrays. [Patch](fix.patch)

## Current development validation

Reproduced on the editable build of [upstream `main` at `3539ba4f1`](https://github.com/pydata/xarray/commit/3539ba4f15850b2eb4ff5cff2e8ddc11feabf3da) with Python 3.14.10. The shallow checkout reports version `10000.dev1+g3539ba4f1`. Both regression tests failed before the patch. All 136 covariance and correlation tests selected from `test_computation.py` passed afterward. Ruff passed on the changed files. [Current development output](evidence/development.txt) · [Patched output](evidence/patched.txt) · [Before tests](evidence/before-tests.txt) · [After tests](evidence/after-tests.txt)

## Prior reports and attempted fixes

The original covariance work already used an `N - ddof` denominator. Issue #4349 and PR #4089 concern whether to omit missing observations before estimating covariance. Open PR #11682 proposes a single-pass calculation for lower memory usage and explicitly keeps its existing `ddof` behavior. Its diff leaves the nonpositive divisor untreated. Searches of public issue and PR titles, bodies, and comments for `cov` with `ddof`, negative variance, and insufficient degrees of freedom, plus the relevant reviews and changelog, found no matching report or fix. [Early covariance PR #3550](https://github.com/pydata/xarray/pull/3550) · [Missing data issue #4349](https://github.com/pydata/xarray/issues/4349) · [Missing data PR #4089](https://github.com/pydata/xarray/pull/4089) · [Open one-pass PR #11682](https://github.com/pydata/xarray/pull/11682)

[Review XARRAY-002](https://github.com/1337isnot1337/scientific-correctness/issues?q=is%3Aissue+XARRAY-002+in%3Atitle) · [Default-branch comparison](../../../prior-art/default-branches.md#xarray-002)
