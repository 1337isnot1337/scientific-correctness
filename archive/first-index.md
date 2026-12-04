# Scientific software correctness audit

The audit verifies correctness defects on each project's current
default branch. Each record contains a reproducer, an analytic
reference, raw output, a local patch with a regression test, and
a prior art search. Nothing was submitted upstream.

The [continuing audit index](second-index.md) contains additional package reports, patches, and test results.

| Current development build | Incorrect result | Reference result | Prior art |
| --- | ---: | ---: | --- |
| [SciPy main `80a1a3e`](../findings/scipy/scipy-001-logrank-ties/README.md), `stats.logrank` with a large tie | p = 0.02631043 | p = 0.48392867 | Exact SciPy bug reported in a scirust PR in October 2026 |
| [NumPy main `f14ff1a`](../findings/numpy/numpy-001-masked-std-mean/README.md), masked-array `std(mean=...)` | SD = 5.65685425 | SD = 4 | Related 2023 review discussion, with no exact report found for the merged `std` call |
| [SciPy main `80a1a3e`](../findings/scipy/scipy-002-spearman-mixed-dtypes/README.md), `spearmanrho` with integer timestamps and floating-point readings | rho = 0.77459667 | rho = 1 | No report found for false ties caused by mixed-dtype promotion in `spearmanrho` |
| [SciPy main `80a1a3e`](../findings/scipy/scipy-003-chatterjee-false-ties/README.md), `chatterjeexi` with large integer timestamps | ξ = 0 | ξ = 0.4 | Prior report concerns actual ties in the input. No report found for ties introduced by the conversion. |
| [scikit-learn main `5f8d767`](../findings/scikit-learn/sklearn-001-fbeta-narrow-scalar/README.md), `fbeta_score` with `np.int8(16)` | F-beta = 1 | F-beta = 257/385 | Lodestar reported overflow for large Python floats. No exact report found for narrow NumPy scalars. |
| [pandas main `4e25e60`](../findings/pandas/pandas-001-ewm-time-precision/README.md), time-based `ewm` | Mean = 0.5 at 1 ns and 1.0 with a fractional half-life | Mean = 2/3 and 4/5 | The non-nanosecond support PR changed unit conversion. No report found for either precision failure. |
| [Xarray main `3539ba4`](../findings/xarray/xarray-001-weighted-quantile-overflow/README.md), weighted median with `uint8` weights | Median = 2.88888889 | Median = 42/17 | Exact quantile mechanism and fix appear in open [PR #11882](https://github.com/pydata/xarray/pull/11882/files). |
| [Matplotlib main `8737c37`](../findings/matplotlib/matplotlib-001-boundarynorm-large-palette/README.md), `BoundaryNorm` with a 65,536-color palette | Last in-range index = −1 | Last in-range index = 65,535 | An older dtype report concerns in-place multiplication. No report found for this palette-size overflow. |
| [Matplotlib main `8737c37`](../findings/matplotlib/matplotlib-002-boundarynorm-rounding/README.md), `BoundaryNorm` interpolation for a 256-color palette | Indices 254 and 50 | Indices 255 and 51 | Related review concerns the bin boundaries. No report found for the interpolation rounding error. |
| [NumPy main `f14ff1a`](../findings/numpy/numpy-002-cov-weight-scaling/README.md), `cov` with equal analytical weights of `1e-200` | Sample variance = 1 | Sample variance = 2 | PyTorch has a related weight-sum overflow report. No matching NumPy report found. |
| [scikit-learn main `5f8d767`](../findings/scikit-learn/sklearn-002-max-error-integers/README.md), `max_error` with small unsigned targets | Maximum error = 255 | Maximum error = 1 | An older report concerns MSE. No exact report found for overflow in `max_error`. |
| [JAX main `a7f09b8`](../findings/jax/jax-001-poisson-cdf-boundary/README.md), Poisson CDF immediately below 1 | Probability = 0.73575890 | Probability = 0.36787944 | The original CDF PR introduced the expression. No matching report found for rounding at the integer boundary. |
| [JAX main `a547964`](../findings/jax/jax-002-poisson-entropy/README.md), Poisson entropy and gradient at large finite means | Entropy = `inf`, gradient = 0 in separate float32 examples | Entropy ≈ 45.087211, gradient ≈ `4.702e-38` | An earlier fix addressed NaN gradients from unselected branches. No matching report found for this overflow or loss of a normal gradient. |
| [PyTorch main `baa569b`](../findings/pytorch/pytorch-001-half-cauchy-cdf/README.md), half-Cauchy CDF near zero | Probability = 0 | Probability ≈ `1.59e-21` | The open full-Cauchy precision PR leaves this cancellation in half-Cauchy. No matching report found for the half-Cauchy CDF. |
| [PyTorch main `61c6a1b`](../findings/pytorch/pytorch-003-mixture-zero-weight/README.md), mixture moments with zero-weight Student's t components | Mean or variance = `NaN` | Mean = 3 and variance = 4/3 | Related upstream issue concerns batch shape. No report found for contamination of the moments by unselectable components. |
| [PyTorch main `61c6a1b`](../findings/pytorch/pytorch-004-continuous-bernoulli-cdf/README.md), continuous Bernoulli CDF at `x = 1e-20`, `p = 0.75` | Probability = 0 | Probability ≈ `5.49e-21` | Prior `expm1` change covers the log normalizer. No report found for lower-tail cancellation in the CDF. |
| [SciPy main `00e6b06`](../findings/scipy/scipy-004-lombscargle-offset/README.md), floating-mean `lombscargle` with large measurement offset | Normalized power = −0.0004643 or `inf` | Normalized power ≈ 0.26021114 | Prior negative-power fix addressed ill-conditioned frequencies. No matching report found for cancellation from the measurement offset. |
| [SciPy main `4096008`](../findings/scipy/scipy-005-lombscargle-weights/README.md), `lombscargle` with weights scaled near binary64 limits | Normalized power = `NaN` | Same normalized power as at ordinary scale | No matching report found for overflow in this function's weight normalization. |
| [SciPy main `4096008`](../findings/scipy/scipy-006-circular-dispersion/README.md), circular variance and standard deviation of two nearly identical directions | Both return zero | Variance ≈ `5e-19` and standard deviation ≈ `1e-9` in the float64 example | Earlier precision fixes addressed angle scaling and resultant overshoot. No matching report found for this loss of dispersion. |

[Prior art and current-branch verification](../prior-art/scipy-numpy/README.md)

[PyTorch quantile screening](../findings/pytorch/pytorch-002-quantile-interpolation/README.md) records a path to an already documented interpolation overflow.

The audit began with statsmodels. Its zero-cell meta-analysis correction
and fractional percentile labels were already fixed on main, and
an existing PR addresses numerical cancellation in Cochran's Q.
The audit then reproduced the SciPy and NumPy issues above.
[Zero-cell correction](https://github.com/statsmodels/statsmodels/pull/10301) · [Percentile labels](https://github.com/statsmodels/statsmodels/pull/10954) · [Cochran's Q](https://github.com/statsmodels/statsmodels/pull/11129)

Each linked report identifies the tested revision and provides its own reproduction instructions.
