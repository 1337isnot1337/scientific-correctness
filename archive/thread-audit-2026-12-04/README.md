# December 3–4 scientific software audit

The findings below were reproduced with public APIs and compared with analytic answers. Each packet includes the affected versions, a standalone reproduction, captured output, a patch with regression coverage, and the results of the public upstream search. Captured output uses `<audit-root>` for the local source and test directories.

| Package | Finding | Verification |
| --- | --- | --- |
| R survival | [Brier score includes already-censored subjects](../../findings/survival/survival-001-brier-horizon/README.md) | Current master, development version 3.8-14. Patched Brier tests pass. |
| SciPy | [Circular statistics change under a large common offset](../../findings/scipy/scipy-012-circular-large-offset/README.md) | Development wheel with the relevant current-main files verified byte for byte. 181 patched circular-statistics tests passed across two array backends. |
| NumPy | [Covariance modifies caller-supplied frequency weights](../../findings/numpy/numpy-007-cov-weight-mutation/README.md) | Current-main covariance source on a development wheel. All 17 patched covariance tests passed. |
| pandas | [Exponentially weighted means lose short timestamp intervals](../../findings/pandas/pandas-001-ewm-time-precision/supplemental/pandas-ewm-timestamp-precision/README.md) | Current-main EWM source on a development wheel. Patched EWM and groupby window tests recorded 455 passes. |
| statsmodels | [Zero-frequency observations change weighted quantiles](../../findings/statsmodels/statsmodels-003-quantile-zero-frequency/README.md) | Exact current-main implementation on a development wheel. All 106 patched weightstats tests passed. |
| Xarray | [Trapezoidal integration gives wrong results for boolean and integer inputs](../../findings/xarray/xarray-003-trapezoid-integral-arithmetic/README.md) | Current main from source. 1,766 patched Dataset and duck-array tests passed. |
| Astropy | [Simultaneous observations split across a shared bin edge](../../findings/astropy/astropy-001-downsample-shared-edge/README.md) | Official development wheel at current main. 2,875 patched time-series tests passed. |
| Astropy | [Integer downsampling truncates means and can wrap sums](../../findings/astropy/astropy-002-downsample-reduction-dtype/README.md) | Official development wheel at current main. 2,878 patched time-series tests passed. |
| scikit-learn | [Poisson and Gamma deviance collapse to zero near equal predictions](../../findings/scikit-learn/sklearn-006-deviance-near-equality/README.md) | Current Python sources on a development wheel. 4,140 patched metric tests passed. |
| scikit-learn | [Median and max absolute error use wrapped integer residuals](../../findings/scikit-learn/sklearn-002-max-error-integers/supplemental/sklearn-integral-absolute-errors/README.md) | Current Python sources on a development wheel. 4,142 patched metric tests passed. |
| SciPy | [Weighted Stouffer p-values depend on the common weight scale](../../findings/scipy/scipy-008-stouffer-zero-weight/supplemental/scipy-stouffer-weight-scale/README.md) | Current Python source on a development wheel. 2,322 patched stats tests and 49 axis and NaN tests passed. |
| Matplotlib | [Wide finite data ranges map to the wrong colors](../../findings/matplotlib/matplotlib-005-wide-normalization/README.md) | Official development wheel at current main. 418 patched colors and colorbar tests passed. |

Run `Rscript reproduce.R` or `python reproduce.py` from the relevant finding directory with the package version named in the report. Each `fix.patch` applies from the corresponding package repository at the commit named in its finding.

The [prior-art review](../../prior-art/thread-audit-2026-12-04/README.md) records the original three current development heads, the closest previous discussions and code changes, and the limits of the searches. The draft patches are available for review in this registry.

At publication the development heads had advanced for Astropy, NumPy, pandas, and SciPy. The affected modules or functions were unchanged. The original development environments reproduced the results again, with the pandas `NDFrame` module refreshed. The recorded suite counts are from the original revisions. [Development-head comparison and replay](development-heads.txt)

## Candidates with prior reports

NumPy's weighted histogram can lose a bin's small positive total on the general bin-edge path. The example is already tracked in [issue #9465](https://github.com/numpy/numpy/issues/9465) and [closed PR #33439](https://github.com/numpy/numpy/pull/33439), so it was not counted as a new finding.

A separate [scikit-learn screening packet](../../screening/thread-audit-2026-12-04/sklearn/README.md) records two current-development reproductions linked to prior reports.

The [pandas screening packet](../../screening/thread-audit-2026-12-04/pandas/README.md) records an integer distance overflow covered by an open fix.

The [statsmodels screening note](../../screening/thread-audit-2026-12-04/statsmodels/README.md) records a meta-analysis candidate already fixed in current main.

The [Xarray screening note](../../screening/thread-audit-2026-12-04/xarray/README.md) records a weighted-quantile overflow covered by an open fix.

The [Astropy screening note](../../screening/thread-audit-2026-12-04/astropy/README.md) records multidimensional downsampling covered by an open fix.

The [SymPy screening note](../../screening/thread-audit-2026-12-04/sympy/README.md) records existing reports for three distribution defects and a replay of a closed proposal that corrects the distance between disjoint polygons with parallel edges.
