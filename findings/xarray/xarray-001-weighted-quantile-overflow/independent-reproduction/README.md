# xarray weighted-quantile overflow already has an open patch

On development revision `3539ba4f15850b2eb4ff5cff2e8ddc11feabf3da`, the 25th and 75th percentiles of `[0, 10, 20]` change from `[5, 15]` to `[0, 20]` when the equal `uint8` weights are multiplied by 100. The same quantiles return `[NaN, NaN]` with equal float64 weights of `1e155` or `1e-170`. NumPy's unweighted quantile gives `[5, 15]`, the result required for equal weights. Squaring weights before promotion or rescaling produces the incorrect Kish effective sample size. [Pinned xarray revision](https://github.com/pydata/xarray/commit/3539ba4f15850b2eb4ff5cff2e8ddc11feabf3da) · [Reproduction](reproduce.py) · [Development output](development.txt) · [Regression-only patch](regression.patch) · [Test output](before-tests.txt)

Open PR #11882 already covers integer overflow and extreme floating-point scaling in the same helper. Its patch promotes the weights to at least float64 and rescales them before squaring. Issue #9302 concerns how the estimator treats the maximum under unequal weights. The tracked fix preserves that estimator choice. [Open PR #11882](https://github.com/pydata/xarray/pull/11882/files) · [Issue #9302](https://github.com/pydata/xarray/issues/9302)

[Primary report](../README.md)
