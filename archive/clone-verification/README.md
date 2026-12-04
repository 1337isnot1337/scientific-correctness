# Import verification

On December 4, 2026, all 37 catalogued examples ran from a fresh clone of this registry using local development environments. Their numerical outputs matched the archived, unpatched outputs. Twenty-nine primary outputs matched byte for byte. The eight differences in path or build metadata are linked below. The additional xarray reproducer also matched its archived output byte for byte. [Independent xarray run](../../findings/xarray/xarray-001-weighted-quantile-overflow/independent-reproduction/development.txt)

These replays exercised the packaged example files. The original reports document the fail-before and pass-after tests for each draft. The import also verified that every patch in a case directory applies to its recorded upstream revision, including the combined SciPy spectral patch and the second xarray regression.

The JAX midpoint replay used the pinned frontend exported without Git metadata. For the NumPy masked-average and two SciPy statistical replays using different runtime revisions, the relevant implementation files matched across the two builds. The NumPy blob was `78c7b0d93b1d458a4c543f65c388a69da8dc41aa` and the SciPy blob was `cede56db8ec3b04d6efe8179f8e5cb1b19faa7b7`. The branch snapshot records the separate comparison against upstream. [Default-branch comparison](../../prior-art/default-branches.md)

| Case | Original output | Clone replay |
| --- | --- | --- |
| [DASK-001](../../findings/dask/dask-001-corrcoef-bounds/README.md) | [Baseline](../../findings/dask/dask-001-corrcoef-bounds/evidence/development.txt) | Byte-for-byte match |
| [JAX-001](../../findings/jax/jax-001-poisson-cdf-boundary/README.md) | [Baseline](../../findings/jax/jax-001-poisson-cdf-boundary/evidence/poisson-cdf-before.txt) | Byte-for-byte match |
| [JAX-002](../../findings/jax/jax-002-poisson-entropy/README.md) | [Baseline](../../findings/jax/jax-002-poisson-entropy/evidence/baseline-output.txt) | Byte-for-byte match |
| [JAX-003](../../findings/jax/jax-003-midpoint-quantile-overflow/README.md) | [Baseline](../../findings/jax/jax-003-midpoint-quantile-overflow/evidence/development.txt) | JAX build identifier · [Replay](jax-003.txt) |
| [MATPLOTLIB-001](../../findings/matplotlib/matplotlib-001-boundarynorm-large-palette/README.md) | [Baseline](../../findings/matplotlib/matplotlib-001-boundarynorm-large-palette/evidence/before.txt) | Byte-for-byte match |
| [MATPLOTLIB-002](../../findings/matplotlib/matplotlib-002-boundarynorm-rounding/README.md) | [Baseline](../../findings/matplotlib/matplotlib-002-boundarynorm-rounding/evidence/before.txt) | Byte-for-byte match |
| [MATPLOTLIB-003](../../findings/matplotlib/matplotlib-003-ecdf-tail-precision/README.md) | [Baseline](../../findings/matplotlib/matplotlib-003-ecdf-tail-precision/evidence/development.txt) | Byte-for-byte match |
| [MATRIXSTATS-001](../../findings/matrixstats/matrixstats-001-negative-infinite-weight/README.md) | [Baseline](../../findings/matrixstats/matrixstats-001-negative-infinite-weight/evidence/development.txt) | Byte-for-byte match |
| [NETWORKX-001](../../findings/networkx/networkx-001-average-neighbor-degree-multigraph/README.md) | [Baseline](../../findings/networkx/networkx-001-average-neighbor-degree-multigraph/evidence/development.txt) | Byte-for-byte match |
| [NUMPY-001](../../findings/numpy/numpy-001-masked-std-mean/README.md) | [Baseline](../../findings/numpy/numpy-001-masked-std-mean/evidence/main-before-output.txt) | Printed source path · [Replay](numpy-001.txt) |
| [NUMPY-002](../../findings/numpy/numpy-002-cov-weight-scaling/README.md) | [Baseline](../../findings/numpy/numpy-002-cov-weight-scaling/evidence/before.txt) | Byte-for-byte match |
| [NUMPY-003](../../findings/numpy/numpy-003-masked-average-count/README.md) | [Baseline](../../findings/numpy/numpy-003-masked-average-count/evidence/native-development.txt) | Runtime version and revision · [Replay](numpy-003.txt) |
| [PANDAS-001](../../findings/pandas/pandas-001-ewm-time-precision/README.md) | [Baseline](../../findings/pandas/pandas-001-ewm-time-precision/evidence/ewm-before.txt) | Byte-for-byte match |
| [PANDAS-002](../../findings/pandas/pandas-002-corrwith-min-periods/README.md) | [Baseline](../../findings/pandas/pandas-002-corrwith-min-periods/evidence/development.txt) | Editable-build suffix · [Replay](pandas-002.txt) |
| [PANDAS-003](../../findings/pandas/pandas-003-rank-correlation-int64/README.md) | [Baseline](../../findings/pandas/pandas-003-rank-correlation-int64/evidence/development.txt) | Editable-build suffix · [Replay](pandas-003.txt) |
| [PYTORCH-001](../../findings/pytorch/pytorch-001-half-cauchy-cdf/README.md) | [Baseline](../../findings/pytorch/pytorch-001-half-cauchy-cdf/evidence/baseline-output.txt) | Byte-for-byte match |
| [PYTORCH-002](../../findings/pytorch/pytorch-002-quantile-interpolation/README.md) | [Baseline](../../findings/pytorch/pytorch-002-quantile-interpolation/evidence/quantile-output.txt) | Byte-for-byte match |
| [PYTORCH-003](../../findings/pytorch/pytorch-003-mixture-zero-weight/README.md) | [Baseline](../../findings/pytorch/pytorch-003-mixture-zero-weight/evidence/baseline-output.txt) | Byte-for-byte match |
| [PYTORCH-004](../../findings/pytorch/pytorch-004-continuous-bernoulli-cdf/README.md) | [Baseline](../../findings/pytorch/pytorch-004-continuous-bernoulli-cdf/evidence/baseline-output.txt) | Byte-for-byte match |
| [PYTORCH-005](../../findings/pytorch/pytorch-005-half-normal-cdf/README.md) | [Baseline](../../findings/pytorch/pytorch-005-half-normal-cdf/evidence/development.txt) | Byte-for-byte match |
| [PYTORCH-006](../../findings/pytorch/pytorch-006-log-normal-variance/README.md) | [Baseline](../../findings/pytorch/pytorch-006-log-normal-variance/evidence/development.txt) | Byte-for-byte match |
| [PYTORCH-007](../../findings/pytorch/pytorch-007-relaxed-bernoulli-logits/README.md) | [Baseline](../../findings/pytorch/pytorch-007-relaxed-bernoulli-logits/evidence/development.txt) | Byte-for-byte match |
| [SCIPY-001](../../findings/scipy/scipy-001-logrank-ties/README.md) | [Baseline](../../findings/scipy/scipy-001-logrank-ties/evidence/built-main-before-output.txt) | Printed source path · [Replay](scipy-001.txt) |
| [SCIPY-002](../../findings/scipy/scipy-002-spearman-mixed-dtypes/README.md) | [Baseline](../../findings/scipy/scipy-002-spearman-mixed-dtypes/evidence/main-before-output.txt) | Byte-for-byte match |
| [SCIPY-003](../../findings/scipy/scipy-003-chatterjee-false-ties/README.md) | [Baseline](../../findings/scipy/scipy-003-chatterjee-false-ties/evidence/main-before-output.txt) | Byte-for-byte match |
| [SCIPY-004](../../findings/scipy/scipy-004-lombscargle-offset/README.md) | [Baseline](../../findings/scipy/scipy-004-lombscargle-offset/evidence/baseline-output.txt) | Byte-for-byte match |
| [SCIPY-005](../../findings/scipy/scipy-005-lombscargle-weights/README.md) | [Baseline](../../findings/scipy/scipy-005-lombscargle-weights/evidence/baseline-output.txt) | Byte-for-byte match |
| [SCIPY-006](../../findings/scipy/scipy-006-circular-dispersion/README.md) | [Baseline](../../findings/scipy/scipy-006-circular-dispersion/evidence/baseline-output.txt) | Byte-for-byte match |
| [SCIPY-007](../../findings/scipy/scipy-007-expectile-zero-weight-endpoints/README.md) | [Baseline](../../findings/scipy/scipy-007-expectile-zero-weight-endpoints/evidence/development.txt) | Runtime version · [Replay](scipy-007.txt) |
| [SCIPY-008](../../findings/scipy/scipy-008-stouffer-zero-weight/README.md) | [Baseline](../../findings/scipy/scipy-008-stouffer-zero-weight/evidence/native-development.txt) | Runtime version and revision · [Replay](scipy-008.txt) |
| [SKLEARN-001](../../findings/scikit-learn/sklearn-001-fbeta-narrow-scalar/README.md) | [Baseline](../../findings/scikit-learn/sklearn-001-fbeta-narrow-scalar/evidence/before.txt) | Byte-for-byte match |
| [SKLEARN-002](../../findings/scikit-learn/sklearn-002-max-error-integers/README.md) | [Baseline](../../findings/scikit-learn/sklearn-002-max-error-integers/evidence/before.txt) | Byte-for-byte match |
| [SKLEARN-003](../../findings/scikit-learn/sklearn-003-likelihood-ratio-overflow/README.md) | [Baseline](../../findings/scikit-learn/sklearn-003-likelihood-ratio-overflow/evidence/development.txt) | Byte-for-byte match |
| [STATSMODELS-001](../../findings/statsmodels/statsmodels-001-kaplan-meier-zero/README.md) | [Baseline](../../findings/statsmodels/statsmodels-001-kaplan-meier-zero/evidence/development.txt) | Byte-for-byte match |
| [STATSMODELS-002](../../findings/statsmodels/statsmodels-002-study-intervals/README.md) | [Baseline](../../findings/statsmodels/statsmodels-002-study-intervals/evidence/development.txt) | Byte-for-byte match |
| [XARRAY-001](../../findings/xarray/xarray-001-weighted-quantile-overflow/README.md) | [Baseline](../../findings/xarray/xarray-001-weighted-quantile-overflow/evidence/before.txt) | Byte-for-byte match |
| [XARRAY-002](../../findings/xarray/xarray-002-covariance-degrees-of-freedom/README.md) | [Baseline](../../findings/xarray/xarray-002-covariance-degrees-of-freedom/evidence/development.txt) | Byte-for-byte match |
