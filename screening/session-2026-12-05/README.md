# December 5 screening notes

These checks found no new defect, or found behavior that is already reported, follows a stated convention, or repeats a mechanism already in the catalog. All comparisons used independent implementations or exact arithmetic. Environment: Python 3.14.10, NumPy 2.5.5, SciPy 1.18.1.

## Matched independent references

| Project and revision | Checked |
| --- | --- |
| pingouin 0.7.0 (main `3d4db65`) | `multicomp` (Holm, Šidák, BH and BY FDR, with NaN), Cohen's d, Hedges' g (uses the 1 − 3/(4n − 9) approximation), CLES, `mwu`, `wilcoxon`, all six ICC forms, Cronbach's alpha, `rm_anova` with Greenhouse–Geisser epsilon and Mauchly's test, percentage bend and biweight midcorrelation, Kendall, Spearman, partial correlation, JZS Bayes factors (numerical integration), `power_ttest`, weighted circular mean, resultant length, Rayleigh and V tests, circular correlation, Harrell–Davis quantiles |
| statsmodels 0.15.0 | `proportion_confint` with every method at x = 0, 1, n − 1 and n, including the inverted binomial test endpoints. The Anderson–Darling path became [STATSMODELS-005](../../findings/statsmodels/statsmodels-005-anderson-darling-upper-tail/README.md) |
| Polars main `bb50785` and 2.2.0 | `rolling_*_by` on time windows with all `closed` options, fixed-window rolling statistics other than weighted variance ([POLARS-001](../../findings/polars/polars-001-weighted-rolling-variance/README.md)), EWM, `corr` and `cov` with nulls and ties, grouped and streaming variance, `hist`, `interpolate_by` |
| Astropy main `49b9347` and 8.0.3 | biweight location and scale, `mad_std`, `sigma_clipped_stats`, weighted circular statistics, Poisson intervals for positive counts and background, binomial intervals, Kuiper probabilities for D above 1/N ([ASTROPY-003](../../findings/astropy/astropy-003-kuiper-below-minimum/README.md) covers D ≤ 1/N), histogram bin rules, Bayesian blocks |
| lifelines 0.30.3 (main `7a8fc34`) | Kaplan–Meier with weights and delayed entry, Greenwood intervals, Nelson–Aalen, log-rank with every weighting, restricted mean survival time |

## Observed and set aside

| Project | Observation | Reason |
| --- | --- | --- |
| Astropy | `poisson_conf_interval(n, interval="kraft-burrows-nousek", background=b)` raises `ValueError: expected a positive input` when n = 0 or b = 0, on 8.0.3 and main. | Reported by clarkf19 in [astropy#20880](https://github.com/astropy/astropy/issues/20880), which was closed as not planned without comment. The proposed fix, [PR #20888](https://github.com/astropy/astropy/pull/20888), was closed automatically under the new-contributor process. |
| Astropy | `circstd([1, 1 + 1e-9, 1 + 2e-9])` returns 0; the small-angle standard deviation is 8.2e-10. | Same 1 − R cancellation as [SCIPY-006](../../findings/scipy/scipy-006-circular-dispersion/README.md). |
| Polars | On 2.2.0, `quantile(0.5, "linear")` of `[-1e308, 1e308]` returns inf (exact 0), and `"midpoint"` of `[1e308, 1.7e308]` returns inf (exact 1.35e308). `entropy()` of `[1e308, 1e308]` returns −0.0 (exact ln 2). | Inputs within a factor of two of the largest double. The entropy case repeats the [SciPy entropy screening](../scipy-entropy-weight-overflow/README.md). Not pursued. |
| Polars | Tz-aware `rolling_sum_by` with a `1d` period disagreed with a reference in 3 of 2,487 randomized windows. All 3 started on the repeated local hour of 2025-10-26 in Europe/London; the reference took the earlier of the two instants. | Choosing between the two instants of an ambiguous wall time is a convention. |
| Polars | `corr` returns null with no complete pairs and NaN with one. | Convention. |
| lifelines | `concordance_index([1, 2, 3, 4], 2**53 + [1, 2, 3, 4])` returns 0.9167. | Integer predictions above 2⁵³ round to tied float64 values. |
