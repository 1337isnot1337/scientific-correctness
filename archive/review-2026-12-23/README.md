# Review, December 23, 2026

This review covers the 44 records that had no independent check. It also reruns the 43 records of the [December 4 audit](../audit-2026-12-04/README.md) on current development builds. Two findings have since been fixed upstream and a third in part, and eight have been reported there. Four drafts had to be rebased, and the rebased patches still need a second reviewer.

An AI agent did this work. It wrote a separate randomized check for each new record and computed the expected values without using the record's own scripts. For prior art it searched only for issues and pull requests opened since December 3. The earlier searches were not repeated.

## Method

For each Python draft, two copies of the installed development package were made: one with only the draft's test changes, the other with the whole draft. The check ran on the unpatched package and on the patched copy. The new tests ran on both copies, then the complete test modules that the draft touches ran on both, and the two sets of failures were compared. A fix in compiled code was tested by building the package or extension twice from the same commit. Each check is a single script that prints its counts. Run it in an environment that holds the package to be tested.

```sh
python checks/numpy-006.py
```

[Check scripts](checks) · [Printed output, unpatched and patched](output)

| Environment | Versions |
| --- | --- |
| Python packages | CPython 3.14 · NumPy 2.7.0.dev0 (`46adbee`) · SciPy 2.1.0.dev0 (`af57b4e`), run with `SCIPY_ARRAY_API=1` · pandas 3.2.0.dev0 (`da086f8`) · scikit-learn 1.11.dev0 · Matplotlib 3.12.0.dev1094 (`f0f561f78`) · xarray 2026.12.1.dev78 (`9e82a1087`) · Dask 2026.11.0.post38 (`b1e40047e`) · NetworkX 3.7.1rc0.dev0 |
| Astropy | 9.0.0.dev89 (`859c5de84`) with NumPy 2.6.0rc1 |
| statsmodels | built from main `20eb31a52` with NumPy 2.5.5, SciPy 1.18.1 and pandas 3.1.2 |
| PyTorch | 2.17.0.dev20261223+cpu (`101b53ec4`) |
| JAX | 0.12.3.dev20261223 |
| CPython | main `e67114d12`, built from source |
| Polars | 2.2.0, and `polars-compute` built from main `c03d504a4` |
| R | R 4.5.3 · survival 3.8.12 with `brier.R` from main `1de4ea139` · matrixStats 1.6.0 |

The implementation files changed by the NumPy, SciPy, pandas, scikit-learn, Astropy, Matplotlib and xarray drafts were compared with the default branches on December 23. They match the tested builds, apart from documentation and import changes in two SciPy files and an unrelated `count` change in xarray.

## New reviews

Every row was confirmed. In each touched module the draft's own tests were the only failures without the draft, and nothing failed with it.

| Record | Independent check: unpatched → patched | New tests | Touched test modules | Note |
| --- | --- | --- | --- | --- |
| [ASTROPY-001](../../findings/astropy/astropy-001-downsample-shared-edge/README.md) · [#49](https://github.com/1337isnot1337/scientific-correctness/issues/49) | Exact bin means. 16 of 101 plotted bins wrong with repeated times on a shared edge, and 138 of 500 random series raised `ValueError` or `IndexError` → no wrong bin, no exception. [Output](output/astropy-001.txt) | 2 fail → pass | 36 → 38 passed |  |
| [ASTROPY-002](../../findings/astropy/astropy-002-downsample-reduction-dtype/README.md) · [#50](https://github.com/1337isnot1337/scientific-correctness/issues/50) | Exact rational bins. Integer columns and quantities: 476 of 1,544 bins wrong or `TypeError` → 0. Float columns: 0 before and after. [Output](output/astropy-002.txt) | 6 fail → pass | 35 → 41 passed |  |
| [ASTROPY-003](../../findings/astropy/astropy-003-kuiper-below-minimum/README.md) · [#93](https://github.com/1337isnot1337/scientific-correctness/issues/93) | V ≥ 1/N always, so the probability is 1 at or below it. 1,962 of 3,000 values differed from 1 → 0. The two-sample cases with n = 2, 3, 4 gave 0, 1 − 0.77i and 1.5 → 1. [Output](output/astropy-003.txt) | 11 fail → pass | 88 → 99 passed |  |
| [CPYTHON-001](../../findings/cpython/cpython-001-normal-overlap/README.md) · [#71](https://github.com/1337isnot1337/scientific-correctness/issues/71) | mpmath, checked by direct integration. Close widths 92, adjacent widths 400, offsets 189, tiny ratios 266 of 400 wrong → 0. Ordinary 0 before and after. [Output](output/cpython-001.txt) | 6 fail → pass | `test_statistics` 411 tests: only the new ones fail → all pass |  |
| [CPYTHON-002](../../findings/cpython/cpython-002-kde-bounds/README.md) · [#72](https://github.com/1337isnot1337/scientific-correctness/issues/72) | Exact rational kernels. Nanosecond coordinates 1,082 of 1,202, mixed 687 of 1,197, fine spacing 261 of 1,208 wrong, and 130 probabilities or densities out of range → 0. Ordinary 0 before and after. [Output](output/cpython-002.txt) | 15 fail → pass | `test_statistics` 407 tests: only the new ones fail → all pass |  |
| [MATPLOTLIB-005](../../findings/matplotlib/matplotlib-005-wide-normalization/README.md) · [#51](https://github.com/1337isnot1337/scientific-correctness/issues/51) | Exact rational normalization. Limits spanning the full dtype range: `Normalize` 419 of 1,134 (float16), 438 of 1,218 (float32) and 954 of 1,113 (float64) wrong, `PowerNorm` 871, 1,044 and 954, and its inverse wrong in every case → 0. Half-range and ordinary limits 0 before and after. [Output](output/matplotlib-005.txt) | 11 fail, 2 pass → 13 pass | 332 → 343 passed |  |
| [NUMPY-006](../../findings/numpy/numpy-006-polynomial-domain-translation/README.md) · [#48](https://github.com/1337isnot1337/scientific-correctness/issues/48) | Exact rational offset. Off by more than 4 ε in 402 (float16), 1,098 (float32) and 1,210 (float64) of 4,000 domains → 0. [Output](output/numpy-006.txt) | 6 fail → pass | 10 → 16 passed |  |
| [NUMPY-007](../../findings/numpy/numpy-007-cov-weight-mutation/README.md) · [#52](https://github.com/1337isnot1337/scientific-correctness/issues/52) | Exact rational covariance. A repeated call failed with `TypeError` because the first call had overwritten the caller’s weights → no mutation and no wrong value in 1,200 calls. [Output](output/numpy-007.txt) | 2 fail → pass | 1,543 → 1,545 passed |  |
| [NUMPY-008](../../findings/numpy/numpy-008-histogram-density-range/README.md) · [#61](https://github.com/1337isnot1337/scientific-correctness/issues/61) | Exact rational density. 15 of 400 two-dimensional and 1 of 400 four-dimensional wide-range cases wrong → 0. Output for ordinary data is bit-identical. [Output](output/numpy-008.txt) | 5 fail → pass | 89 → 94 passed |  |
| [NUMPY-009](../../findings/numpy/numpy-009-complex-sign-magnitude/README.md) · [#64](https://github.com/1337isnot1337/scientific-correctness/issues/64) | Exact unit vector. Subnormal inputs 970, 1,290 and 1,308 of 1,500 wrong (complex64, complex128, clongdouble), top of range 40, 32 and 38 → 0. Ordinary, zero, infinite and NaN inputs unchanged. [Output](output/numpy-009.txt) | 6 fail → pass | 4,797 → 4,803 passed | C change, tested with two builds of the same commit |
| [NUMPY-010](../../findings/numpy/numpy-010-masked-complex-covariance/README.md) · [#65](https://github.com/1337isnot1337/scientific-correctness/issues/65) | Exact complex covariance. 483 of 483 covariances and 470 of 470 correlations wrong → 0. [Output](output/numpy-010.txt) | 8 fail → pass | 146 → 154 passed | Long double input now keeps its precision |
| [NUMPY-011](../../findings/numpy/numpy-011-isclose-finite-complex/README.md) · [#66](https://github.com/1337isnot1337/scientific-correctness/issues/66) | mpmath norms. 43 and 42 of 6,000 distant pairs accepted (complex64, complex128) → 0. Ordinary scale 0 before and after. [Output](output/numpy-011.txt) | 6 fail → pass | 1,727 → 1,733 passed |  |
| [NUMPY-012](../../findings/numpy/numpy-012-gradient-byte-order/README.md) · [#70](https://github.com/1337isnot1337/scientific-correctness/issues/70) | Exact slopes. 549 of 1,500 byte-swapped grids wrong on 2.6.0rc1, none on the December 19 build without the draft. [Output](output/numpy-012.txt) | 2 pass without the draft | 1,545 → 1,545 passed | [Fixed upstream](#numpy-012) |
| [NUMPY-013](../../findings/numpy/numpy-013-nanvar-precision/README.md) · [#76](https://github.com/1337isnot1337/scientific-correctness/issues/76) | Exact variance. Four widening dtype pairs wrong in 366, 398, 400 and 400 of 400 → 0. Four other pairs 0 before and after. [Output](output/numpy-013.txt) | 10 fail → pass | 1,274 → 1,284 passed |  |
| [NUMPY-014](../../findings/numpy/numpy-014-periodic-integer-interpolation/README.md) · [#77](https://github.com/1337isnot1337/scientific-correctness/issues/77) | Exact remainders. Epoch knots 1,170 of 2,260, epoch queries 1,688 of 3,124, large periods 1,405 of 2,932 wrong → 0. [Output](output/numpy-014.txt) | 14 fail, 1 pass → 15 pass | 1,544 → 1,558 passed | [Combined draft reviewed](#numpy-014) |
| [NUMPY-015](../../findings/numpy/numpy-015-stone-histogram-range/README.md) · [#84](https://github.com/1337isnot1337/scientific-correctness/issues/84) | Exact Stone loss. The returned grid missed the minimum in 111 of 149 cases → 0. [Output](output/numpy-015.txt) | 3 fail → pass | 88 → 91 passed |  |
| [PANDAS-004](../../findings/pandas/pandas-004-float32-extrapolation/README.md) · [#47](https://github.com/1337isnot1337/scientific-correctness/issues/47) | Exact line. float32 index 1,997 of 2,056 near one, 1,303 of 2,008 ordinary, 1,279 of 2,036 wide → 0. [Output](output/pandas-004.txt) | 3 fail → pass | 235 → 238 passed | [float64 limit](#pandas-004) |
| [PANDAS-005](../../findings/pandas/pandas-005-weighted-window-endpoints/README.md) · [#74](https://github.com/1337isnot1337/scientific-correctness/issues/74) | Exact weighted sums and means. Left, both and neither windows 3,595 of 5,167 wrong → 0. Right-closed windows 0 before and after. [Output](output/pandas-005.txt) | 26 fail, 8 pass → 34 pass | 294 → 320 passed |  |
| [PANDAS-006](../../findings/pandas/pandas-006-integer-moment-centering/README.md) · [#78](https://github.com/1337isnot1337/scientific-correctness/issues/78) | Exact moments. 64-bit integers with a large offset 3,140 of 3,140 wrong → 0. Nanosecond standard deviation 0 → 4 ns. Other dtypes and offsets 0 before and after. [Output](output/pandas-006.txt) | 33 fail → pass | 216 → 249 passed |  |
| [PYTORCH-009](../../findings/pytorch/pytorch-009-pareto-moment-overflow/README.md) · [#39](https://github.com/1337isnot1337/scientific-correctness/issues/39) | Exact moments. Large scale and shape together: 1,413 to 1,500 of 1,500 wrong in float16, bfloat16, float32 and float64 → 0. Ordinary 0 before and after. `gradcheck` passes. [Output](output/pytorch-009.txt) | 6 fail → pass | 244 → 250 passed |  |
| [SCIPY-009](../../findings/scipy/scipy-009-russellrao-weights/README.md) · [#45](https://github.com/1337isnot1337/scientific-correctness/issues/45) | Exact distance. Wide weights 88 of 600 wrong in the scalar function, `pdist` and `cdist`; ordinary 6, 7 and 7 → 0. [Output](output/scipy-009.txt) | 4 fail → pass | 1,031 → 1,035 passed | C++ change, tested with a rebuilt extension |
| [SCIPY-010](../../findings/scipy/scipy-010-slerp-unit-sphere/README.md) · [#46](https://github.com/1337isnot1337/scientific-correctness/issues/46) | 500 of 500 coincident points off the unit sphere accepted → all rejected. Coincident unit points unchanged. [Output](output/scipy-010.txt) | 2 fail → pass | 91 → 93 passed |  |
| [SCIPY-011](../../findings/scipy/scipy-011-ttest-rel-integer-difference/README.md) · [#57](https://github.com/1337isnot1337/scientific-correctness/issues/57) | Exact differences. 65 to 147 of 150 wrong for each of eight integer dtypes, in `scipy.stats` and `mstats` → 0. [Output](output/scipy-011.txt) | 5 fail, 2 pass → 7 pass | 1,513 → 1,518 passed |  |
| [SCIPY-012](../../findings/scipy/scipy-012-circular-large-offset/README.md) · [#53](https://github.com/1337isnot1337/scientific-correctness/issues/53) | mpmath. Variance wrong in 199 to 388 of 400 at offsets of 2³⁰ and 2⁵⁰ and in 400 of 400 far from the interval → 0. Ordinary degrees and radians 0 before and after. [Output](output/scipy-012.txt) | 3 fail → pass | 100 → 103 passed |  |
| [SCIPY-013](../../findings/scipy/scipy-013-power-divergence-limits/README.md) · [#60](https://github.com/1337isnot1337/scientific-correctness/issues/60) | mpmath, 1,600 bits. λ near 0: 552 of 600 wrong, 104 with the wrong 5% decision. λ near −1: 355 wrong, 22 wrong decisions, 24 negative or NaN → 0. [Output](output/scipy-013.txt) | 14 fail → pass | 1,367 → 1,381 passed |  |
| [SCIPY-014](../../findings/scipy/scipy-014-expectile-coordinate-scale/README.md) · [#62](https://github.com/1337isnot1337/scientific-correctness/issues/62) | Exact root of the piecewise linear equation. Tiny scales 162 and 160 of 300 wrong (float32, float64), huge scales 9 and 141 wrong or non-finite → 0. [Output](output/scipy-014.txt) | 9 fail → pass | 1,367 → 1,376 passed |  |
| [SCIPY-015](../../findings/scipy/scipy-015-discrete-laplace-moments/README.md) · [#68](https://github.com/1337isnot1337/scientific-correctness/issues/68) | mpmath closed form, confirmed by direct summation. Variance 855 and kurtosis 155 of 1,500 wrong → 0. [Output](output/scipy-015.txt) | 5 fail → pass | 2,601 → 2,606 passed |  |
| [SCIPY-016](../../findings/scipy/scipy-016-boltzmann-near-uniform/README.md) · [#69](https://github.com/1337isnot1337/scientific-correctness/issues/69) | mpmath sums. 435 to 669 of 900 wrong for each of pmf, cdf, sf, ppf and four moments, 348 quantiles outside the support → 0. [Output](output/scipy-016.txt) | 5 fail → pass | 89 → 94 passed |  |
| [SCIPY-017](../../findings/scipy/scipy-017-empirical-distance-coordinates/README.md) · [#73](https://github.com/1337isnot1337/scientific-correctness/issues/73) | Exact distances. Epoch, 2⁵³ and top-of-uint64 coordinates 145 to 250 of 250 wrong for W₁, energy and 2-D W₁ → 0. Small integers, uint8 and floats 0 before and after. [Output](output/scipy-017.txt) | 11 fail → pass | 1,367 → 1,378 passed |  |
| [SCIPY-018](../../findings/scipy/scipy-018-robust-integer-slopes/README.md) · [#75](https://github.com/1337isnot1337/scientific-correctness/issues/75) | Exact slopes. Epoch and top-of-uint64 data 295 to 300 of 300 wrong for all four slope functions → 0. [Output](output/scipy-018.txt) | 9 fail → pass | 211 → 220 passed | Slopes only; the intercept prototype was not reviewed |
| [SCIPY-019](../../findings/scipy/scipy-019-logsumexp-weight-range/README.md) · [#79](https://github.com/1337isnot1337/scientific-correctness/issues/79) | mpmath. Non-finite for a finite result in 306 (positive) and 328 (signed) of 1,500 → 0. [Output](output/scipy-019.txt) | 2 fail → pass | 407 → 409 passed |  |
| [SCIPY-020](../../findings/scipy/scipy-020-seuclidean-reciprocal/README.md) · [#83](https://github.com/1337isnot1337/scientific-correctness/issues/83) | mpmath. `seuclidean` with variances from 1e−323 to 1e−300: 1,296 of 1,500 non-finite → 0. [Output](output/scipy-020.txt) | 1 fails → passes | 1,031 → 1,032 passed | [`cdist` limit](#scipy-020) |
| [SKLEARN-006](../../findings/scikit-learn/sklearn-006-deviance-near-equality/README.md) · [#54](https://github.com/1337isnot1337/scientific-correctness/issues/54) | mpmath. Predictions close to the targets: 362 Poisson and 338 gamma of 400 wrong in float64, 400 and 400 in float32 → 0. Extreme ratios 135 and 73 of 400 wrong in float64, 131 and 55 in float32 → 0. [Output](output/sklearn-006.txt) | 11 fail → pass | 28 → 39 passed | [Combined draft reviewed](#sklearn-006) |
| [SKLEARN-007](../../findings/scikit-learn/sklearn-007-weighted-median-boundary/README.md) · [#59](https://github.com/1337isnot1337/scientific-correctness/issues/59) | Exact weighted median. Weights of 2⁻⁵⁴: 728 medians and 690 percentiles of 1,200 wrong; mixed scales 319 and 286 → 0. Unit scale 0 before and after. [Output](output/sklearn-007.txt) | 6 fail → pass | 121 → 127 passed |  |
| [SKLEARN-008](../../findings/scikit-learn/sklearn-008-nan-euclidean-excluded-values/README.md) · [#63](https://github.com/1337isnot1337/scientific-correctness/issues/63) | Exact distances. 752, 2,470, 857 and 1,975 of 14,000 wrong, and 35 of 230 imputations used the wrong donor → 0. [Output](output/sklearn-008.txt) | 6 fail → pass | 377 → 383 passed |  |
| [SKLEARN-009](../../findings/scikit-learn/sklearn-009-integer-ranking/README.md) · [#67](https://github.com/1337isnot1337/scientific-correctness/issues/67) | Exhaustive orderings. 100 to 176 of 250 wrong for DCG, NDCG and LRAP in each of seven integer dtypes → 0. Floats 0 before and after. [Output](output/sklearn-009.txt) | 12 fail → pass | 252 → 264 passed |  |
| [SKLEARN-010](../../findings/scikit-learn/sklearn-010-gnb-incremental-smoothing/README.md) · [#80](https://github.com/1337isnot1337/scientific-correctness/issues/80) | Exact class variance plus the current smoothing term. 310 of 400 incremental fits wrong → 0. Single batches 0 before and after. [Output](output/sklearn-010.txt) | 4 fail → pass | 98 → 102 passed |  |
| [SKLEARN-011](../../findings/scikit-learn/sklearn-011-davies-bouldin-scale/README.md) · [#82](https://github.com/1337isnot1337/scientific-correctness/issues/82) | mpmath. Data scaled by 1e−9: 400 of 400 returned 0; 1e±170: 400 wrong → 0. Unit scale 0 before and after. [Output](output/sklearn-011.txt) | 5 fail, 1 pass → 6 pass | 51 → 56 passed |  |
| [STATSMODELS-003](../../findings/statsmodels/statsmodels-003-quantile-zero-frequency/README.md) · [#55](https://github.com/1337isnot1337/scientific-correctness/issues/55) | Literal replication. Quartiles of tables with zero-frequency rows 797 of 1,166 wrong → 0. [Output](output/statsmodels-003-004-005.txt) | 2 fail → pass | 380 → 382 passed | [Probability rounding remains](#statsmodels-003) |
| [STATSMODELS-004](../../findings/statsmodels/statsmodels-004-holm-missing-decisions/README.md) · [#81](https://github.com/1337isnot1337/scientific-correctness/issues/81) | 50-digit Holm and Holm–Šidák. 896 of 2,436 families rejected a missing p-value → 0. Adjusted p-values and complete families 0 wrong before and after. [Output](output/statsmodels-003-004-005.txt) | 10 fail → pass | 626 → 636 passed |  |
| [STATSMODELS-005](../../findings/statsmodels/statsmodels-005-anderson-darling-upper-tail/README.md) · [#95](https://github.com/1337isnot1337/scientific-correctness/issues/95) | mpmath. 7 of 80 statistics infinite and 13 with relative error above 1e−9 → 0. [Output](output/statsmodels-003-004-005.txt) | 3 fail → pass | 484 → 487 passed |  |
| [SURVIVAL-001](../../findings/survival/survival-001-brier-horizon/README.md) · [#56](https://github.com/1337isnot1337/scientific-correctness/issues/56) | Redistribute-to-the-right weights. Horizons just after an observed time 2,405 of 5,377 wrong, later horizons 37 → 0. At observed times 0 before and after. [Output](output/survival-001.txt) | updated `tests/brier.R` stops → completes | `tests/brier.R`, the only test file that uses `brier` |  |

### POLARS-001

[POLARS-001](../../findings/polars/polars-001-weighted-rolling-variance/README.md) · [#89](https://github.com/1337isnot1337/scientific-correctness/issues/89) was confirmed on the current release, 2.2.0, and on main `c03d504a4`. A small program called the public Rust kernel `rolling_var` on 6,000 random series, and the results were compared with exact weighted variances. With a common offset, 11,332 of 15,289 windows were wrong. In all, 3,000 results were negative, and 3,126 windows of equal values did not give 0. With the draft no result is wrong or negative. In 46 windows of equal values it still returns a positive number, smaller than a ten-millionth of the squared rounding error of the value.

The four cases in the draft's tests are wrong before the change and right after it when passed to the kernel, and the 18 rolling tests of the Rust crate pass on both. The Python tests were not run, because that needs a full build of the Python package. The patch stays a draft for that reason. [Check program](checks/polars-001-wvar.rs) · [Output](output/polars-001.txt)

### XARRAY-003

Xarray fixed half of this finding on December 16. Issue #12031 by lance-lii and PR #12036 by 1915rising cast boolean and integer **samples** to floating point before integrating. **Coordinates** still wrap. On main, unsigned descending coordinates gave a wrong integral in 298 of 596 small-integer cases, and int64 coordinates spanning most of their range in 14 of 613. The original draft corrects all of them, but two of its 16 new tests now fail with it applied. They expect −0.5 for opposite-sign int64 samples, and the merged cast returns 0. The [rebased patch](../../findings/xarray/xarray-003-trapezoid-integral-arithmetic/rebased-2026-12-23.patch) keeps only the coordinate change. Its six tests fail on main. With it, all 626 tests of the module pass and every checked integral matches exact arithmetic. The patch stays a draft. [Upstream issue](https://github.com/pydata/xarray/issues/12031) · [Merged fix](https://github.com/pydata/xarray/pull/12036) · [Output](output/xarray-003.txt)

## Limits and changes since the reports

### NUMPY-012

NumPy fixed this on December 18, before a final 2.6 release. PR #33749 by Sebastian Berg views the coordinates as unsigned integers in their own byte order and tests both encodings. The wrong slopes reproduce on 2.6.0rc1. The draft is no longer needed. [Merged fix](https://github.com/numpy/numpy/pull/33749) · [Output](output/numpy-012.txt)

### NUMPY-014

The first draft leaves large periods wrong in all 1,405 failing cases and adds a last-knot regression, where it returns 1 instead of 9. The combined draft in `wide-period/` corrects both. It is the one reviewed here. [Combined draft](../../findings/numpy/numpy-014-periodic-integer-interpolation/wide-period/fix.patch) · [Output for both](output/numpy-014.txt)

### PANDAS-004

Float64 index coordinates near the end of the range still overflow when subtracted. They gave a wrong extrapolation in 165 of 1,952 cases with and without the draft, which changes narrower dtypes only.

### SCIPY-020

`cdist(..., "seuclidean")` computes the same distance in C++ and also takes a reciprocal. It was wrong in 295 of 1,500 cases with tiny variances and 44 of 1,500 with huge ones, before and after the draft, which changes the scalar function only.

### SKLEARN-006

The first draft leaves widely separated predictions wrong. The combined draft in `ratio-range/` corrects both ranges. It is the one reviewed here. [Combined draft](../../findings/scikit-learn/sklearn-006-deviance-near-equality/ratio-range/fix.patch) · [Output for both](output/sklearn-006.txt)

### STATSMODELS-003

Probabilities such as j/N that are rounded in binary can still select the neighbouring observation. This affected 123 of 1,100 tables with zero-frequency rows after the draft, and 19 of 246 tables without such rows before and after. It is the separate rounding problem in [statsmodels #8667](https://github.com/statsmodels/statsmodels/issues/8667).

## Upstream reports since December 3

A search of each project's tracker for issues and pull requests opened since December 3 found these reports of the same errors. All were found on December 23.

| Record | Report | What was checked |
| --- | --- | --- |
| [JAX-003](../../findings/jax/jax-003-midpoint-quantile-overflow/README.md) | [PR #43662](https://github.com/jax-ml/jax/pull/43662) by Vineeth-Varanasi, open | At `8d2a1194e`, the reproducer prints the expected values |
| [NETWORKX-001](../../findings/networkx/networkx-001-average-neighbor-degree-multigraph/README.md) | [Issue #9170](https://github.com/networkx/networkx/issues/9170) by ZackaryLoevseth, closed by rossbar without a change | The reply says the semantics of parallel edges are not always well defined. The weighted example is below every neighbour degree under any reading |
| [NUMPY-004](../../findings/numpy/numpy-004-weighted-quantile-endpoints/README.md) | [PR #33590](https://github.com/numpy/numpy/pull/33590) by nilparra-dev, open | At `db550a5ab`, the reproducer matches the exact values |
| [NUMPY-005](../../findings/numpy/numpy-005-signed-bin-width/README.md) | [PR #33592](https://github.com/numpy/numpy/pull/33592) by tomfc23, closed without merging | Not run |
| [SCIPY-011](../../findings/scipy/scipy-011-ttest-rel-integer-difference/README.md) | [Issue #27073](https://github.com/scipy/scipy/issues/27073) by lesshaste and [PR #27075](https://github.com/scipy/scipy/pull/27075) by ege-arhan, open | At `0cec6de11`, six narrow integer dtypes are right. int64 and uint64 are still wrong in 69 and 64 of 150 cases, and `mstats.ttest_rel` is unchanged |
| [SKLEARN-002](../../findings/scikit-learn/sklearn-002-max-error-integers/README.md) | [Issue #35640](https://github.com/scikit-learn/scikit-learn/issues/35640) by lance-lii, open | No linked patch |
| [SKLEARN-009](../../findings/scikit-learn/sklearn-009-integer-ranking/README.md) | [Issue #35738](https://github.com/scikit-learn/scikit-learn/issues/35738) by andreazulian17-bit, open. [PR #35801](https://github.com/scikit-learn/scikit-learn/pull/35801) by Abhhikumbhar, closed without merging | At `2d1331fed`, all seven integer dtypes are right |
| [STATSMODELS-003](../../findings/statsmodels/statsmodels-003-quantile-zero-frequency/README.md) | [PR #11558](https://github.com/statsmodels/statsmodels/pull/11558) by nikolas-sapa, open | At `d5abe6bb5`, the same results as the draft |

## Audited records on December 23

The reproducers of all 43 audited records ran again on the builds above. The discrepancy persists in 42. The new tests of the Dask, Matplotlib, NetworkX, NumPy, pandas, SciPy, scikit-learn, statsmodels and xarray drafts were also rerun. They fail without the draft and pass with it, except as described here. The PyTorch, JAX and matrixStats tests were not rerun. PYTORCH-002 has no patch and PANDAS-002 has only a test, which still fails.

| Record | Change since the audit |
| --- | --- |
| [STATSMODELS-002](../../findings/statsmodels/statsmodels-002-study-intervals/README.md) | Fixed upstream on December 11 by nilparra-dev in PR #11460. On main `20eb31a52` the reproducer prints the expected intervals, and the draft's two tests pass without the draft. Release 0.15.0 is still affected. [Merged fix](https://github.com/statsmodels/statsmodels/pull/11460) |
| [STATSMODELS-001](../../findings/statsmodels/statsmodels-001-kaplan-meier-zero/README.md) | Survival still rises after reaching zero in 387 of 3,918 random delayed-entry samples. Main now computes the zero mask with `isclose`, so the draft no longer applies. The [rebased patch](../../findings/statsmodels/statsmodels-001-kaplan-meier-zero/rebased-2026-12-23.patch) gives no rise and matches the exact product limit. All 298 survival function tests pass. [Output](output/statsmodels-001.txt) |
| [SCIPY-004](../../findings/scipy/scipy-004-lombscargle-offset/README.md) | `lombscargle` was ported to the array API, so the draft's NumPy calls no longer fit. The [rebased patch](../../findings/scipy/scipy-004-lombscargle-offset/rebased-2026-12-23.patch) uses the array API. For offsets from 1e8 to 1e14, 298 of 298 powers were wrong → 0. 9 tests fail → pass, and all 165 spectral tests pass. An `array_api_strict` input gives the same result. [Output](output/scipy-004.txt) |
| [SCIPY-005](../../findings/scipy/scipy-005-lombscargle-weights/README.md) | Same port. The [rebased patch](../../findings/scipy/scipy-005-lombscargle-weights/rebased-2026-12-23.patch) makes the same change with array API calls. 4 tests fail → pass, and all 160 spectral tests pass |

Two drafts that the auditor had revised were checked again by a different agent. MATPLOTLIB-003 drew a wrong complementary probability in 160 of 291 plots with widely spread weights, and in none with the revised draft. SKLEARN-005 returned a wrong coefficient in 378 of 600 cases with wide weight scales and 168 of 600 with a rare class, and in none with the revised draft. [MATPLOTLIB-003 output](output/matplotlib-003.txt) · [SKLEARN-005 output](output/sklearn-005.txt)
