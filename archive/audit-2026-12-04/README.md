# Audit, December 4, 2026

All 43 records in the registry on December 4, 2026 were rechecked independently of the original investigations. The audit asked three questions of each record. Is the reported behavior a bug for a sensible input, judged against an independent reference? Does the draft patch fix it without breaking neighbouring tests? Are the description, numbers and prior-art citations accurate? A ✅ in the registry's Audited column means all three held, after the corrections listed below. Records added later have no mark until they are audited.

## Method

Packages came from nightly wheels installed into new environments, separate from those used in the investigations. matrixStats was built from a fresh clone. For each draft, two copies of the installed package were made: one with only the patch's test changes, the other with the full patch. Each reproducer ran against the unpatched package and the patched copy, and the new regressions ran against both copies. Neighbouring test modules ran on the patched copy, and on the unpatched one where the counts are compared. Expected values were checked against independent references: exact rational arithmetic, mpmath, closed-form derivations, SciPy distributions or base R. Where a patch had a plausible weak point, randomized comparisons against the exact reference were added. Every prior-art link was checked on GitHub for state, author and title. In the results table, an arrow reads unpatched → patched, and a single test count is from the patched run.

Test counts can differ from the finding READMEs when a nightly differs from the investigator's build or has other optional dependencies. None of those differences involved a failure caused by a patch. The scikit-learn classification module had ten failures on the unpatched nightly. Its `*_warnings` tests caught `csr_matrix` deprecation warnings from the SciPy development build. The same ten tests failed with every patch.

| Environment | Versions |
| --- | --- |
| Python packages | CPython 3.14.10 · NumPy 2.6.0.dev0 (`61ae52f`) · SciPy 2.0.0.dev0 (`9542bb9`), run with `SCIPY_ARRAY_API=1` · pandas 3.2.0.dev0 (`2e82c4e`) · Matplotlib 3.12.0.dev997 (`8737c377d`) · statsmodels 0.15.1.dev1893 (`39a9456e5`) · NetworkX 3.7.1rc0.dev0 (`ca5b71c`) · xarray 2026.12.1.dev1 (`3539ba4`) · Dask 2026.11.0.post33 (`62beea4`) · scikit-learn 1.10.dev0 · Array API Strict 2.6.1 · mpmath 1.5.0a2 |
| PyTorch | 2.17.0.dev20261204+cpu (`c9373e9`), tests from the same commit |
| JAX | jax and jaxlib 0.12.2.dev20261204 (`99bf9f8`), tests from the same commit |
| R | R 4.6.2 · matrixStats built from `197c138` |

The NumPy nightly predates the revision pinned by NUMPY-004 and NUMPY-005. Its histogram module and weighted quantile code were identical to that revision.

## Results

| Record | Example: unpatched → patched | New tests | Neighbouring tests | Result |
| --- | --- | --- | --- | --- |
| [DASK-001](../../findings/dask/dask-001-corrcoef-bounds/README.md) | ±1.0000000000000002 → ±1; `arccos` NaN → 0 | 2 fail → pass | array routines 728 passed, 5 xfailed | ✅ |
| [JAX-001](../../findings/jax/jax-001-poisson-cdf-boundary/README.md) | 0.7358 → 0.3679 just below an integer | fail → pass, default and 64-bit | Poisson 48 passed (54 in 64-bit mode) | ✅ |
| [JAX-002](../../findings/jax/jax-002-poisson-entropy/README.md) | inf → 45.087 and 355.617; zero gradient → reference | fail → pass | Poisson 49 passed (57 in 64-bit mode) | ✅ |
| [JAX-003](../../findings/jax/jax-003-midpoint-quantile-overflow/README.md) | inf → 49984 and 2.5e38; 30,000 random float16 pairs all correctly rounded | 8 fail → pass | selected quantile tests 61 passed | ✅ · [README corrected](#jax-003) |
| [MATPLOTLIB-001](../../findings/matplotlib/matplotlib-001-boundarynorm-large-palette/README.md) | Table exact, including the `OverflowError` | 4 fail → pass | `test_colors.py` 333 passed | ✅ |
| [MATPLOTLIB-002](../../findings/matplotlib/matplotlib-002-boundarynorm-rounding/README.md) | 254, 50, 254 → 255, 51, 255 | 2 fail → pass | `test_colors.py` 331 passed | ✅ |
| [MATPLOTLIB-003](../../findings/matplotlib/matplotlib-003-ecdf-tail-precision/README.md) | 0 → 1e-20 | 4 fail → pass | ECDF 6 passed; `test_axes.py` 927 passed, 18 skipped | ✅ · [patch corrected](#matplotlib-003) |
| [MATPLOTLIB-004](../../findings/matplotlib/matplotlib-004-hexbin-marginal-edge/README.md) | Marginal 7 → 10 (sum) and 7 → 5 (mean); empty log marginal → [2, 1] | 3 fail → pass | hexbin 11 → 14 passed; 197 changed pixels, all in the vertical marginal | ✅ |
| [MATRIXSTATS-001](../../findings/matrixstats/matrixstats-001-negative-infinite-weight/README.md) | 20, 20, NA → 15, 60, 20, matching base R `median` | updated test script fails → passes | 4 weighted-median test scripts pass | ✅ |
| [NETWORKX-001](../../findings/networkx/networkx-001-average-neighbor-degree-multigraph/README.md) | 1.0 and 0.4286 → 5/3 and 12/7 | 4 fail → pass | assortativity 75 passed | ✅ |
| [NUMPY-001](../../findings/numpy/numpy-001-masked-std-mean/README.md) | 5.657 → 4 | 2 fail → pass | `numpy.ma` 4,445 passed, 2 xfailed | ✅ |
| [NUMPY-002](../../findings/numpy/numpy-002-cov-weight-scaling/README.md) | Table exact | 8 fail → pass | `numpy.lib` 5,070 → 5,078 passed | ✅ |
| [NUMPY-003](../../findings/numpy/numpy-003-masked-average-count/README.md) | inf → 65536; `ValueError` → correct counts | 2 fail → pass | `numpy.ma` 4,445 passed | ✅ |
| [NUMPY-004](../../findings/numpy/numpy-004-weighted-quantile-endpoints/README.md) | Table exact; of 37,306 random endpoint queries, 6,378 wrong before and none after | 8 fail → pass | function base and NaN functions 2,802 → 2,810 passed | ✅ |
| [NUMPY-005](../../findings/numpy/numpy-005-signed-bin-width/README.md) | Table exact | 6 fail → pass | histograms and 2-D base 133 → 139 passed | ✅ |
| [PANDAS-001](../../findings/pandas/pandas-001-ewm-time-precision/README.md) | 0.5 → 2/3; 1.0 → 0.8 | 2 fail → pass | window 9,051 passed, 53 skipped, 1 xfailed | ✅ |
| [PANDAS-002](../../findings/pandas/pandas-002-corrwith-min-periods/README.md) | About 1 instead of NaN for every method | 6 fail (test-only record) | — | ✅ |
| [PANDAS-003](../../findings/pandas/pandas-003-rank-correlation-int64/README.md) | Table exact | 6 fail → pass | covariance and correlation 126 passed, 2 skipped | ✅ · [README corrected](#pandas-003) |
| [PYTORCH-001](../../findings/pytorch/pytorch-001-half-cauchy-cdf/README.md) | README values reproduced | fail → pass | `test_distributions.py` 246 passed, 2 skipped | ✅ |
| [PYTORCH-002](../../findings/pytorch/pytorch-002-quantile-interpolation/README.md) | Probe reproduces; quoted PR text confirms the earlier report | screening record, no patch | — | ✅ |
| [PYTORCH-003](../../findings/pytorch/pytorch-003-mixture-zero-weight/README.md) | NaN mixture mean and variance → 3 and 4/3 | 2 fail → pass | `test_distributions.py` 246 passed, 2 skipped | ✅ |
| [PYTORCH-004](../../findings/pytorch/pytorch-004-continuous-bernoulli-cdf/README.md) | 0 or −0 → reference to float precision | 2 fail → pass | `test_distributions.py` 246 passed, 2 skipped | ✅ |
| [PYTORCH-005](../../findings/pytorch/pytorch-005-half-normal-cdf/README.md) | 0 → 3.99e-21 | 2 fail → pass | `test_distributions.py` 246 passed, 2 skipped | ✅ |
| [PYTORCH-006](../../findings/pytorch/pytorch-006-log-normal-variance/README.md) | NaN → reference variances | 2 fail → pass | `test_distributions.py` 246 passed, 2 skipped | ✅ |
| [PYTORCH-007](../../findings/pytorch/pytorch-007-relaxed-bernoulli-logits/README.md) | −inf → −998.61; sample logit shift → 5 | 6 fail, 2 pass → 8 pass | `test_distributions.py` 252 passed, 2 skipped | ✅ |
| [PYTORCH-008](../../findings/pytorch/pytorch-008-weibull-variance/README.md) | 0 and −1.1e-16 → mpmath reference | 3 fail, 1 pass → 4 pass | `test_distributions.py` 248 passed, 2 skipped | ✅ |
| [SCIPY-001](../../findings/scipy/scipy-001-logrank-ties/README.md) | z 2.2216, p 0.0263 → 0.7000, 0.4839; denominator NaN → 0.5637 | fail → pass | survival and censored data 36 passed, 1 skipped | ✅ |
| [SCIPY-002](../../findings/scipy/scipy-002-spearman-mixed-dtypes/README.md) | Table exact; the `spearmanr` comparison (0.7746) holds | 8 fail → pass | `scipy.stats` 19,358 passed | ✅ |
| [SCIPY-003](../../findings/scipy/scipy-003-chatterjee-false-ties/README.md) | Table exact | 8 fail → pass | `scipy.stats` 19,358 passed | ✅ |
| [SCIPY-004](../../findings/scipy/scipy-004-lombscargle-offset/README.md) | Table exact | 9 fail → pass | — | ✅ |
| [SCIPY-005](../../findings/scipy/scipy-005-lombscargle-weights/README.md) | NaN → reference at both scales | 4 fail → pass | spectral 199 passed | ✅ |
| [SCIPY-006](../../findings/scipy/scipy-006-circular-dispersion/README.md) | Table exact | 18 fail → pass | test file 268 passed, 2 skipped, 15 xfailed | ✅ · [test corrected](#scipy-006) |
| [SCIPY-007](../../findings/scipy/scipy-007-expectile-zero-weight-endpoints/README.md) | 0/9 → 2/5 | fail → pass on every backend | expectile 20 passed, 40 skipped | ✅ |
| [SCIPY-008](../../findings/scipy/scipy-008-stouffer-zero-weight/README.md) | NaN → 1.64485 and 0.05 | 6 fail → pass | `TestCombinePvalues` 132 passed | ✅ |
| [SKLEARN-001](../../findings/scikit-learn/sklearn-001-fbeta-narrow-scalar/README.md) | Table exact, including the `OverflowError` | 6 fail → pass | classification 256 passed, plus the 10 known failures | ✅ |
| [SKLEARN-002](../../findings/scikit-learn/sklearn-002-max-error-integers/README.md) | Table exact | 10 fail and 2 controls pass → 12 pass | regression metrics 40 passed | ✅ |
| [SKLEARN-003](../../findings/scikit-learn/sklearn-003-likelihood-ratio-overflow/README.md) | (0.694, 1.441) → (3, 1/3) | 1 fail → pass | classification 251 passed, plus the 10 known failures | ✅ |
| [SKLEARN-004](../../findings/scikit-learn/sklearn-004-kappa-weight-scaling/README.md) | Table exact; 8,895 random cases within 3.9e-16 of the exact score | 9 fail, 1 pass → 10 pass | classification 260 passed, plus the 10 known failures | ✅ |
| [SKLEARN-005](../../findings/scikit-learn/sklearn-005-matthews-rare-class/README.md) | Table exact | 7 fail → pass | classification 257 passed, plus the 10 known failures; common MCC tests 30 passed | ✅ · [patch improved](#sklearn-005) |
| [STATSMODELS-001](../../findings/statsmodels/statsmodels-001-kaplan-meier-zero/README.md) | 5e-17 → 0 | fail → pass | duration 128 passed | ✅ · [patch corrected](#statsmodels-001) |
| [STATSMODELS-002](../../findings/statsmodels/statsmodels-002-study-intervals/README.md) | Normal intervals → t intervals, matching SciPy `t.ppf` | 2 fail → pass | meta-analysis 61 passed | ✅ |
| [XARRAY-001](../../findings/xarray/xarray-001-weighted-quantile-overflow/README.md) | Table exact; 42/17 derived by hand | 10 fail → pass | weighted 525 → 535 passed | ✅ |
| [XARRAY-002](../../findings/xarray/xarray-002-covariance-degrees-of-freedom/README.md) | [−0.5, inf, 5] → [NaN, NaN, 5] | 2 fail → pass | covariance and correlation 136 passed | ✅ |

## Corrections made during the audit

### SCIPY-006

The regression identified each function with `func is stats.circvar`. Under SciPy's lazy Dask wrapper that comparison is false, so after the patch the test checked a variance against the standard-deviation formula and failed. The test now looks each function up by name. The implementation is unchanged and passed all 250 existing tests on every backend.

### MATPLOTLIB-003

The draft called `np.cumulative_sum(..., include_initial=True)`, which first appeared in NumPy 2.1. Matplotlib supports NumPy 2.0. The patch now builds the same right-tail sums with `np.cumsum` and a leading zero.

### STATSMODELS-001

The draft's `log1p(-d/n)` returned NaN when a weighted risk set with delayed entry rounded below its event weight. Four observations with weight 0.1, one with delayed entry, gave `[0, nan]` where the unpatched code gives zero. In a random search, 9,329 of 20,000 weighted cases produced a non-finite value. The patch now caps `d/n` at one, which removes all of them, and adds a test for the weighted case. The diff's hunk headers were corrected to match.

### SKLEARN-005

The draft chose the larger marginal of each class by comparing rounded totals. When the true and predicted totals rounded to the same value, the covariance term cancelled. Weights `[2, 2**40, 1.5 * 2**301]` with labels `[0, 1, 2]` and predictions `[1, 2, 2]` gave 6.74370e-7 against the exact 6.74350e-7. Upstream returns 0. The patch now compares the row and column error sums and adds a regression for this case. Across 2,965 random tables with up to four classes and weights from 2⁻³⁰¹ to 3 × 2³⁰⁰, the largest absolute error fell from 6.7 × 10⁻¹¹ to 3.3 × 10⁻¹⁶. The changed files report the same Ruff 0.12.2 findings as the unpatched files.

### PANDAS-003

The README said PR #49032 fixed `corrwith` rank assignment with true ties. That PR was never merged. It went stale after the change that caused the regression was reverted in PR #49140. The text now says so and links the revert.

### JAX-003

The link labelled “Weighted endpoint issue #42190” points to a merged pull request. The label and URL now say PR.
