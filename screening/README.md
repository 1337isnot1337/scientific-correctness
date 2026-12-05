# Screening decisions

These records preserve earlier reports, known behavior, and leads with outstanding questions. They can prevent a second investigation of the same mechanism.

| Project | Observation | Evidence |
| --- | --- | --- |
| CPython | Reversing two adjacent floats gives zero correlation and slope. Upstream previously reviewed the same rounded-mean mechanism with timestamp data. | [Outputs and prior proposals](cpython-centering/README.md) |
| SciPy | A zero input with zero weight yields NaN in the geometric mean. Maintainers considered this an acceptable result and closed the report. | [Prior discussion](https://github.com/scipy/scipy/issues/19647) · [Recorded output](scipy/output.txt) |
| SciPy | A log-uniform distribution with very close endpoints can return NaN probabilities and an infinite density. Earlier work identifies related log subtraction in SciPy and the same normalizing-width failure in Apache Commons Statistics. | [Reproduction and prior work](scipy/loguniform-narrow-support/README.md) |
| SciPy | For integer samples `[2**53, 2**53 + 1, 2**53]`, `find_peaks` returns an empty index array. Direct neighboring integer comparisons give index 1. The contract, prior art and implications for peak properties still need review. | [Reproducer](scipy/reproduce.py) · [Output](scipy/output.txt) |
| SciPy | Entropy returns 0 for two equal weights of `1e308`. An open upstream PR uses scaling to avoid overflowing the normalization sum. | [Current replay and prior work](scipy-entropy-weight-overflow/README.md) |
| data.table | The default rolling variance can stay at 0.75 or zero after a large observation leaves the window. Explicit recalculation gives 1. | [Development reproduction and source analysis](data.table-rolling-variance/README.md) |
| SymPy | The covariance term in product uncertainty propagation and the lower-bound behavior in linear programming each match earlier reports. | [Screening and primary sources](sympy/SCREENING.md) |
| NumPy | A Kaiser window with beta 800 returns NaN even at its center. A 2022 report identified overflow and supplied a scaled-Bessel solution. | [Reproduction and prior art](numpy-kaiser/README.md) |
| NumPy | A three-point complex polynomial fit returns a negative slope variance. An earlier covariance proposal already supplies the required conjugation. | [Reproducer and prior work](numpy-complex-polyfit/README.md) |
| NumPy | Previous reports cover masked observations counted by histograms and cancellation of a small weight in a separate bin. Both reproduced on the current revision. | [Examples and earlier proposals](numpy-histogram/README.md) |
| NumPy | Trapezoidal integration with narrow integer samples or coordinates already has an upstream patch. | [Screening and primary sources](numpy-trapezoid/SCREENING.md) |
| NumPy | Float16 missing-aware means and medians can overflow. The examples match prior reports. Narrow output buffers also overflow on representable final statistics. | [Replay and prior work](numpy-nan-reduction-overflow/README.md) |
| pandas | Weighted rolling variance rotates the weights as the window advances. An upstream issue and proposed fixes document this. | [Screening and primary sources](../findings/pandas/pandas-001-ewm-time-precision/evidence/SCREENING.md) |
| pandas | A nanosecond midpoint now interpolates correctly when timestamps are index coordinates. As observed values near 2025, the midpoint still rounds down by one nanosecond. The 2015 NaT discussion identified precision loss in this conversion. | [Output and upstream history](pandas-temporal-interpolation/README.md) |
| JAX | Rare-event binomial probability loses precision. The original implementation review identified the cancellation. | [Screening and primary sources](../findings/jax/jax-001-poisson-cdf-boundary/evidence/SCREENING.md) |
| scikit-learn | Search records for narrow F-beta scalars and zero-weight classification examples. | [F-beta search](scikit-learn/fbeta-prior-art.txt) · [F1 search](scikit-learn/f1-prior-art.txt) |
| SciPy | Canberra distance at the minimum int64 value was reported by sauravsingla and fixed in October 2026. On December 4, the distance to zero was exactly 1 in both scalar argument orders and in both pairwise functions. | [Original report](https://github.com/scipy/scipy/issues/26486) · [Merged fix by kaushikgunasekaren](https://github.com/scipy/scipy/pull/26492) · [Tested revision](https://github.com/scipy/scipy/commit/5d9605d01d086dbaa1f41f48636f39adabca85af) |
| Matplotlib | Weighted ECDF compression with tied values was fixed by rishi02102017 in November 2026. On December 4, the compressed and full curves for samples `[1, 1, 2]` with weights `[1, 2, 1]` both gave the exact cumulative probability 0.75 at 1. | [Merged fix and tests](https://github.com/matplotlib/matplotlib/pull/32604) · [Tested revision](https://github.com/matplotlib/matplotlib/commit/8737c377dd8dd665a3ef08c5712cd1889a99b831) |
| Multiple | Additional known cases include exact Kendall tails, quantile interpolation, survival analysis, unit conversion in SymPy and Pint, hierarchical decisions in limma, and PyTorch distribution methods. | [Second audit index with individual links](../archive/second-index.md) · [First audit index](../archive/first-index.md) |

Four records in the main catalog have particularly direct prior work. [SciPy log-rank](../findings/scipy/scipy-001-logrank-ties/README.md) · [xarray weighted quantiles](../findings/xarray/xarray-001-weighted-quantile-overflow/README.md) · [pandas correlation thresholds](../findings/pandas/pandas-002-corrwith-min-periods/README.md) · [PyTorch interpolation](../findings/pytorch/pytorch-002-quantile-interpolation/README.md)

Additional December 3–4 screening covers Astropy, pandas, scikit-learn, statsmodels, SymPy and xarray. [Screening notes](thread-audit-2026-12-04/README.md)

The December 4 screening also reproduced location sensitivity in SciPy k-statistics and L-moments, and integer overflow in scikit-learn mutual information. [Examples and earlier upstream discussions](numerical-prior-art-2026-12-04/README.md)
