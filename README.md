# Scientific correctness

A public review registry for numerical and statistical results in scientific software. Each finding links a small example, its expected result, the upstream revision examined, and the evidence gathered so far. The original investigations used AI assistance. The issues track independent review.

**43 records across 12 projects.** 41 have draft fixes and regression tests. The pandas `corrwith` record has a regression test and earlier implementation proposals. The PyTorch interpolation record has a reproducer and an earlier report. Two investigations of xarray weighted quantiles share one record.

[Open review queue](https://github.com/1337isnot1337/scientific-correctness/issues) · [Pilot reviews](https://github.com/1337isnot1337/scientific-correctness/issues?q=is%3Aissue+label%3Apilot) · [Reviewer guide](REVIEWING.md) · [Screening and known cases](screening/README.md) · [Default-branch comparison](prior-art/default-branches.md) · [Fresh-clone verification](archive/clone-verification/README.md)

## Findings

The patch column describes the material in this repository. Review issues carry the independent verdict. A prior-art search applies to the date and sources in its report.

| ID | Finding | Local patch | Review |
| --- | --- | --- | --- |
| DASK-001 | [Dask returns Pearson correlation coefficients outside the documented bounds](findings/dask/dask-001-corrcoef-bounds/README.md) | Draft fix | [Review](https://github.com/1337isnot1337/scientific-correctness/issues/4) |
| JAX-001 | [JAX Poisson CDF crosses an integer boundary early](findings/jax/jax-001-poisson-cdf-boundary/README.md) | Draft fix | [Review](https://github.com/1337isnot1337/scientific-correctness/issues/5) |
| JAX-002 | [JAX Poisson entropy overflows for large finite means](findings/jax/jax-002-poisson-entropy/README.md) | Draft fix | [Review](https://github.com/1337isnot1337/scientific-correctness/issues/6) |
| JAX-003 | [JAX medians and midpoint quantiles can overflow on finite data](findings/jax/jax-003-midpoint-quantile-overflow/README.md) | Draft fix | [Review](https://github.com/1337isnot1337/scientific-correctness/issues/7) |
| MATPLOTLIB-001 | [Matplotlib BoundaryNorm wraps indices for large colormaps](findings/matplotlib/matplotlib-001-boundarynorm-large-palette/README.md) | Draft fix | [Review](https://github.com/1337isnot1337/scientific-correctness/issues/8) |
| MATPLOTLIB-002 | [Matplotlib BoundaryNorm rounds exact color indices down by one](findings/matplotlib/matplotlib-002-boundarynorm-rounding/README.md) | Draft fix | [Review](https://github.com/1337isnot1337/scientific-correctness/issues/9) |
| MATPLOTLIB-003 | [Matplotlib drops small weighted complementary ECDF probabilities](findings/matplotlib/matplotlib-003-ecdf-tail-precision/README.md) | Draft fix | [Review](https://github.com/1337isnot1337/scientific-correctness/issues/10) |
| MATPLOTLIB-004 | [Matplotlib drops boundary observations from hexbin marginals](findings/matplotlib/matplotlib-004-hexbin-marginal-edge/README.md) | Draft fix · related prior work | [Review](https://github.com/1337isnot1337/scientific-correctness/issues/44) |
| MATRIXSTATS-001 | [matrixStats weighted median mishandles infinite weights](findings/matrixstats/matrixstats-001-negative-infinite-weight/README.md) | Draft fix | [Review](https://github.com/1337isnot1337/scientific-correctness/issues/11) |
| NETWORKX-001 | [NetworkX average neighbor degree undercounts parallel edges](findings/networkx/networkx-001-average-neighbor-degree-multigraph/README.md) | Draft fix | [Review](https://github.com/1337isnot1337/scientific-correctness/issues/12) |
| NUMPY-001 | [NumPy MaskedArray.std ignores the supplied mean](findings/numpy/numpy-001-masked-std-mean/README.md) | Draft fix | [Review](https://github.com/1337isnot1337/scientific-correctness/issues/13) |
| NUMPY-002 | [NumPy covariance changes when analytical weights are rescaled](findings/numpy/numpy-002-cov-weight-scaling/README.md) | Draft fix | [Review](https://github.com/1337isnot1337/scientific-correctness/issues/14) |
| NUMPY-003 | [NumPy’s masked average returns an incorrect count](findings/numpy/numpy-003-masked-average-count/README.md) | Draft fix | [Review](https://github.com/1337isnot1337/scientific-correctness/issues/15) |
| NUMPY-004 | [NumPy weighted quantiles can drop the positive-weight minimum or maximum](findings/numpy/numpy-004-weighted-quantile-endpoints/README.md) | Draft fix · related prior work | [Review](https://github.com/1337isnot1337/scientific-correctness/issues/42) |
| NUMPY-005 | [Signed integer bin edges can produce negative histogram probability densities](findings/numpy/numpy-005-signed-bin-width/README.md) | Draft fix · related prior work | [Review](https://github.com/1337isnot1337/scientific-correctness/issues/43) |
| PANDAS-001 | [pandas time-based EWM loses short intervals and fractional half-lives](findings/pandas/pandas-001-ewm-time-precision/README.md) | Draft fix | [Review](https://github.com/1337isnot1337/scientific-correctness/issues/16) |
| PANDAS-002 | [pandas `DataFrame.corrwith` ignores `min_periods` when both inputs are frames](findings/pandas/pandas-002-corrwith-min-periods/README.md) | Test only · prior work | [Review](https://github.com/1337isnot1337/scientific-correctness/issues/17) |
| PANDAS-003 | [pandas rank correlation loses the order of large integers](findings/pandas/pandas-003-rank-correlation-int64/README.md) | Draft fix | [Review](https://github.com/1337isnot1337/scientific-correctness/issues/18) |
| PYTORCH-001 | [PyTorch half-Cauchy CDF drops small positive probabilities](findings/pytorch/pytorch-001-half-cauchy-cdf/README.md) | Draft fix | [Review](https://github.com/1337isnot1337/scientific-correctness/issues/19) |
| PYTORCH-002 | [PyTorch quantile interpolation overflow screening](findings/pytorch/pytorch-002-quantile-interpolation/README.md) | Example only · prior work | [Review](https://github.com/1337isnot1337/scientific-correctness/issues/3) |
| PYTORCH-003 | [PyTorch mixture moments include undefined zero-weight components](findings/pytorch/pytorch-003-mixture-zero-weight/README.md) | Draft fix | [Review](https://github.com/1337isnot1337/scientific-correctness/issues/2) |
| PYTORCH-004 | [PyTorch continuous Bernoulli CDF loses small positive probabilities](findings/pytorch/pytorch-004-continuous-bernoulli-cdf/README.md) | Draft fix | [Review](https://github.com/1337isnot1337/scientific-correctness/issues/20) |
| PYTORCH-005 | [PyTorch HalfNormal CDF rounds small positive probabilities to zero](findings/pytorch/pytorch-005-half-normal-cdf/README.md) | Draft fix | [Review](https://github.com/1337isnot1337/scientific-correctness/issues/21) |
| PYTORCH-006 | [PyTorch log-normal variance can return NaN for a finite spread](findings/pytorch/pytorch-006-log-normal-variance/README.md) | Draft fix | [Review](https://github.com/1337isnot1337/scientific-correctness/issues/22) |
| PYTORCH-007 | [PyTorch RelaxedBernoulli loses large logits in sampling and log-density](findings/pytorch/pytorch-007-relaxed-bernoulli-logits/README.md) | Draft fix | [Review](https://github.com/1337isnot1337/scientific-correctness/issues/23) |
| PYTORCH-008 | [PyTorch returns zero or negative Weibull variance at large concentration](findings/pytorch/pytorch-008-weibull-variance/README.md) | Draft fix · related prior work | [Review](https://github.com/1337isnot1337/scientific-correctness/issues/38) |
| SCIPY-001 | [SciPy logrank can report a false positive when event times are tied](findings/scipy/scipy-001-logrank-ties/README.md) | Draft fix · prior work | [Review](https://github.com/1337isnot1337/scientific-correctness/issues/24) |
| SCIPY-002 | [SciPy spearmanrho loses the order of mixed-dtype observations](findings/scipy/scipy-002-spearman-mixed-dtypes/README.md) | Draft fix | [Review](https://github.com/1337isnot1337/scientific-correctness/issues/25) |
| SCIPY-003 | [SciPy chatterjeexi creates ties when converting large integers](findings/scipy/scipy-003-chatterjee-false-ties/README.md) | Draft fix | [Review](https://github.com/1337isnot1337/scientific-correctness/issues/26) |
| SCIPY-004 | [SciPy floating-mean Lomb–Scargle loses power accuracy with a large measurement offset](findings/scipy/scipy-004-lombscargle-offset/README.md) | Draft fix | [Review](https://github.com/1337isnot1337/scientific-correctness/issues/27) |
| SCIPY-005 | [SciPy Lomb–Scargle overflows when normalizing finite weights](findings/scipy/scipy-005-lombscargle-weights/README.md) | Draft fix | [Review](https://github.com/1337isnot1337/scientific-correctness/issues/1) |
| SCIPY-006 | [SciPy circular dispersion rounds tightly clustered directions to zero](findings/scipy/scipy-006-circular-dispersion/README.md) | Draft fix | [Review](https://github.com/1337isnot1337/scientific-correctness/issues/28) |
| SCIPY-007 | [SciPy expectile endpoints include zero-weight observations](findings/scipy/scipy-007-expectile-zero-weight-endpoints/README.md) | Draft fix | [Review](https://github.com/1337isnot1337/scientific-correctness/issues/29) |
| SCIPY-008 | [SciPy’s weighted Stouffer test returns NaN for a zero-weight endpoint](findings/scipy/scipy-008-stouffer-zero-weight/README.md) | Draft fix | [Review](https://github.com/1337isnot1337/scientific-correctness/issues/30) |
| SKLEARN-001 | [scikit-learn F-beta overflows when it squares beta](findings/scikit-learn/sklearn-001-fbeta-narrow-scalar/README.md) | Draft fix | [Review](https://github.com/1337isnot1337/scientific-correctness/issues/31) |
| SKLEARN-002 | [Scikit-learn max_error wraps integer residuals](findings/scikit-learn/sklearn-002-max-error-integers/README.md) | Draft fix | [Review](https://github.com/1337isnot1337/scientific-correctness/issues/32) |
| SKLEARN-003 | [scikit-learn likelihood ratios can reverse direction after rescaling integer weights](findings/scikit-learn/sklearn-003-likelihood-ratio-overflow/README.md) | Draft fix | [Review](https://github.com/1337isnot1337/scientific-correctness/issues/33) |
| SKLEARN-004 | [Rescaling observation weights makes Cohen’s kappa undefined](findings/scikit-learn/sklearn-004-kappa-weight-scaling/README.md) | Draft fix · related prior work | [Review](https://github.com/1337isnot1337/scientific-correctness/issues/40) |
| SKLEARN-005 | [Matthews correlation returns zero for perfect and inverted predictions with a rare class](findings/scikit-learn/sklearn-005-matthews-rare-class/README.md) | Draft fix · prior work | [Review](https://github.com/1337isnot1337/scientific-correctness/issues/41) |
| STATSMODELS-001 | [statsmodels Kaplan–Meier survival can rise after reaching zero](findings/statsmodels/statsmodels-001-kaplan-meier-zero/README.md) | Draft fix | [Review](https://github.com/1337isnot1337/scientific-correctness/issues/34) |
| STATSMODELS-002 | [statsmodels reuses stale study confidence intervals](findings/statsmodels/statsmodels-002-study-intervals/README.md) | Draft fix | [Review](https://github.com/1337isnot1337/scientific-correctness/issues/35) |
| XARRAY-001 | [Xarray weighted quantiles overflow while squaring weights](findings/xarray/xarray-001-weighted-quantile-overflow/README.md) | Draft fix · prior work | [Review](https://github.com/1337isnot1337/scientific-correctness/issues/36) |
| XARRAY-002 | [xarray covariance can return a negative variance with too few observations](findings/xarray/xarray-002-covariance-degrees-of-freedom/README.md) | Draft fix | [Review](https://github.com/1337isnot1337/scientific-correctness/issues/37) |

## Original audit records

The first index includes numerical comparisons for each of its 19 findings. The second preserves the parallel investigation and its screening decisions. Their report links point into this registry. [First index](archive/first-index.md) · [Second index](archive/second-index.md) · [Initial SciPy and NumPy prior-art investigation](prior-art/scipy-numpy/README.md)

<details>
<summary>Citing a finding</summary>

If a finding informs your work, please cite the specific report or commit you used and credit the original authors of any earlier report or fix it identifies. For the collection, cite Cinna Davis and link to both the [author’s website](https://itsdavis.com/) and the [registry](https://github.com/1337isnot1337/scientific-correctness). [Citation metadata](CITATION.cff)

</details>
