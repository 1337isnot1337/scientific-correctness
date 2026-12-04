# Screening decisions

These records preserve earlier reports, known behavior, and leads with outstanding questions. They can prevent a second investigation of the same mechanism.

| Project | Observation | Evidence |
| --- | --- | --- |
| SciPy | A zero input with zero weight yields NaN in the geometric mean. Maintainers considered this an acceptable result and closed the report. | [Prior discussion](https://github.com/scipy/scipy/issues/19647) · [Recorded output](scipy/output.txt) |
| SciPy | A log-uniform distribution with very close endpoints can return NaN probabilities and an infinite density. Earlier work identifies related log subtraction in SciPy and the same normalizing-width failure in Apache Commons Statistics. | [Reproduction and prior work](scipy/loguniform-narrow-support/README.md) |
| SciPy | For integer samples `[2**53, 2**53 + 1, 2**53]`, `find_peaks` returns an empty index array. Direct neighboring integer comparisons give index 1. The contract, prior art and implications for peak properties still need review. | [Reproducer](scipy/reproduce.py) · [Output](scipy/output.txt) |
| SymPy | The covariance term in product uncertainty propagation and the lower-bound behavior in linear programming each match earlier reports. | [Screening and primary sources](sympy/SCREENING.md) |
| NumPy | Previous reports cover masked observations counted by histograms and cancellation of a small weight in a separate bin. Both reproduced on the current revision. | [Examples and earlier proposals](numpy-histogram/README.md) |
| NumPy | Trapezoidal integration with narrow integer samples or coordinates already has an upstream patch. | [Screening and primary sources](numpy-trapezoid/SCREENING.md) |
| pandas | Weighted rolling variance rotates the weights as the window advances. An upstream issue and proposed fixes document this. | [Screening and primary sources](../findings/pandas/pandas-001-ewm-time-precision/evidence/SCREENING.md) |
| JAX | Rare-event binomial probability loses precision. The original implementation review identified the cancellation. | [Screening and primary sources](../findings/jax/jax-001-poisson-cdf-boundary/evidence/SCREENING.md) |
| scikit-learn | Search records for narrow F-beta scalars and zero-weight classification examples. | [F-beta search](scikit-learn/fbeta-prior-art.txt) · [F1 search](scikit-learn/f1-prior-art.txt) |
| Matplotlib | Weighted ECDF compression with tied values was fixed by rishi02102017 in November 2026. On December 4, the compressed and full curves for samples `[1, 1, 2]` with weights `[1, 2, 1]` both gave the exact cumulative probability 0.75 at 1. | [Merged fix and tests](https://github.com/matplotlib/matplotlib/pull/32604) · [Tested revision](https://github.com/matplotlib/matplotlib/commit/8737c377dd8dd665a3ef08c5712cd1889a99b831) |
| Multiple | Additional known cases include exact Kendall tails, quantile interpolation, survival analysis, unit conversion in SymPy and Pint, hierarchical decisions in limma, and PyTorch distribution methods. | [Second audit index with individual links](../archive/second-index.md) · [First audit index](../archive/first-index.md) |

Four records in the main catalog have particularly direct prior work. [SciPy log-rank](../findings/scipy/scipy-001-logrank-ties/README.md) · [xarray weighted quantiles](../findings/xarray/xarray-001-weighted-quantile-overflow/README.md) · [pandas correlation thresholds](../findings/pandas/pandas-002-corrwith-min-periods/README.md) · [PyTorch interpolation](../findings/pytorch/pytorch-002-quantile-interpolation/README.md)
