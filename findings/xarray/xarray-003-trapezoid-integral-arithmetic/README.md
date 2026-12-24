# Xarray trapezoidal integration gives wrong results for boolean and integer inputs

Verified on the current default branch [3539ba4f1585](https://github.com/pydata/xarray/commit/3539ba4f15850b2eb4ff5cff2e8ddc11feabf3da), using Xarray 2026.12.1.dev1+g3539ba4f1 from the source tree on December 3, 2026 (America/Chicago). Both `integrate()` and `cumulative_integrate()` use Xarray's own trapezoid calculations. [Source verification](evidence/source-check.txt) · [Public call path](https://github.com/pydata/xarray/blob/3539ba4f15850b2eb4ff5cff2e8ddc11feabf3da/xarray/core/dataset.py#L9045-L9066)

## Reproduction and reference

Run `python reproduce.py`. For two samples, the trapezoidal integral is `(x1 - x0) * (y0 + y1) / 2`. The reproduction calculates that expression with Python integers and an exact rational before converting to float. Both APIs give the same erroneous final value for each case below.

| Input | Expected | Current main | Patched |
| --- | ---: | ---: | ---: |
| True indicator at both ends of a unit interval | 1 | 0.5 | 1 |
| Constant int16 signal of 20,000 on a unit interval | 20,000 | −12,768 | 20,000 |
| Constant unit signal with descending uint8 coordinates 8 and 7 | −1 | 255 | −1 |
| Constant unit signal with descending uint64 coordinates one tick apart near 2⁶³ | −1 | about 1.84 × 10¹⁹ | −1 |
| Opposite-sign int64 samples whose exact sum is −1 | −0.5 | −0.5 | −0.5 |

The first case represents a time integral of an indicator mask. The second can arise with a signed 16-bit sensor signal. The descending coordinate examples use signed width, consistent with integration along the supplied coordinate order. [Captured original output](evidence/repro-head.txt) · [Captured patched output](evidence/repro-patched.txt)

## Cause and patch

The original kernels subtract coordinates and add pairs of samples in their input dtypes. Boolean addition collapses two true samples to one. Fixed-width integer addition and subtraction can wrap before the expression becomes floating-point.

[fix.patch](fix.patch) shares the segment calculation across both integration methods. It treats boolean samples as numeric indicators, subtracts unsigned coordinates in the direction that preserves their magnitude, and detects signed subtraction and integer addition that wrapped. This preserves exact small integer coordinate differences before float conversion and preserves cancellation for pairs of opposite-sign int64 samples. Calculations involving integer or boolean inputs can widen to float64.

Fourteen new cases failed on main. All 24 focused tests passed with the patch, including the NumPy and Dask regressions. The broader Dataset and duck-array tests recorded 1,766 passes. The same coordinate-copy test cases were marked xfail and xpass in both the baseline and patched runs. The selected Pint unit tests recorded six passes. A further [720 signed and unsigned cases](evidence/integer-interval-check.txt) agreed with exact rational trapezoids to floating-point precision. Public integration with Array API Strict inputs raised a dtype error in both builds, before reaching this code. [Oracle replay](check_integer_intervals.py) · [Array API check](evidence/array-api-check.txt)

## Upstream status

Searches covered open and closed Xarray issues, PRs and indexed comments, plus the development changelog. I found no matching Xarray report or fix for these integration methods. NumPy has an open PR for analogous boolean and narrow-integer arithmetic in `np.trapezoid()`. Xarray's integration methods call their own kernels, so that change would not fix them. Xarray's open PR #11882 handles a separate weighted-quantile issue. [Search record](evidence/upstream-check.txt) · [Related NumPy PR #33395](https://github.com/numpy/numpy/pull/33395) · [Xarray weighted-quantile PR #11882](https://github.com/pydata/xarray/pull/11882)

Test output is in [the main baseline](evidence/test-head.txt), [the patched regression run](evidence/test-patched.txt), [the broader patched run](evidence/test-dataset-duck-array.txt), [the broader baseline](evidence/test-existing-dataset-duck-array-head.txt), and [the Pint run](evidence/test-pint.txt). The patch and evidence are local.

## Registry review

An independent check on December 23, 2026 confirmed the finding and found that xarray had fixed half of it. PR #12036 by 1915rising, merged on December 16, converts boolean and integer **samples** to floating point. Issue #12031 by lance-lii reported that half. Unsigned descending **coordinates** and wide int64 coordinates still give wrong integrals on main `a6d0975d7`.

Two tests in [the draft](fix.patch) now fail with it applied, because the merged cast returns 0 for opposite-sign int64 samples where they expect −0.5. The [rebased patch](rebased-2026-12-23.patch) keeps only the coordinate change. Its six tests fail on main and pass with it. [Upstream issue](https://github.com/pydata/xarray/issues/12031) · [Merged fix](https://github.com/pydata/xarray/pull/12036) · [Review record](../../../archive/review-2026-12-23/README.md#xarray-003) · [Review #58](https://github.com/1337isnot1337/scientific-correctness/issues/58)
