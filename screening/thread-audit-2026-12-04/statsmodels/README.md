# statsmodels candidate already fixed upstream

The possibility that the DerSimonian–Laird estimator in `combine_effects()` returns a negative between-study variance was reported in [issue #10520](https://github.com/statsmodels/statsmodels/issues/10520) and fixed by [PR #10522](https://github.com/statsmodels/statsmodels/pull/10522). On the checked development head [64d1362e2ddc](https://github.com/statsmodels/statsmodels/commit/64d1362e2ddc1519d11aad0eb9f17fb6fd00d677), the estimator truncates the result at zero. This candidate was excluded.
