# STATSMODELS-005 · Anderson–Darling statistic becomes infinite for one value above 8.3 standard deviations

`statsmodels.stats.diagnostic.anderson_statistic` evaluates log F(y) + log(1 − F(y)) from the CDF value F(y). In float64 the normal CDF rounds to exactly one from about 8.3 standard deviations above the mean, so log(1 − F) is −∞ and the statistic is infinite. `normal_ad` then reports A² = inf with a p-value of 0, even when the exact statistic is small and the test does not reject normality. The lower tail does not round until about −37.7 standard deviations, so negating the data gives the correct result, although the statistic does not depend on the sign of the data. SciPy fixed the same formula in 2016, and R's `nortest::ad.test`, the source of statsmodels' reference values, in 2015. statsmodels' own test suite still asserts that the statistic is infinite.

## Reproduction

The affected function was reproduced on statsmodels development `main` at `64d1362e2ddc1519d11aad0eb9f17fb6fd00d677`, installed from source on December 5, 2026 UTC, and on the released package 0.15.0. `anderson_statistic` and `normal_ad` are identical between the two revisions. The machine used Python 3.14.10, NumPy 2.5.5 and SciPy 1.18.1. [Pinned implementation](https://github.com/statsmodels/statsmodels/blob/64d1362e2ddc1519d11aad0eb9f17fb6fd00d677/statsmodels/stats/_adnorm.py#L44-L74) · [Source verification](evidence/source-check.txt)

```python
import numpy as np
from scipy import stats
from statsmodels.stats.diagnostic import normal_ad

n = 999
y = np.append(stats.norm.ppf((np.arange(1, n + 1) - 0.5) / n), 10.0)
print(normal_ad(y))    # (inf, 0.0); exact (0.6009, 0.1185)
print(normal_ad(-y))   # (0.6009, 0.1185)
```

The [standalone reproducer](reproduce.py) evaluates the same statistic with 40-digit arithmetic (mpmath). Its reference p-value applies `normal_ad`'s own approximation to the exact statistic. In the table, `y` is 999 equally spaced normal quantiles plus one value at 10, whose standardized value is 9.53. The random samples are 9,999 standard normal draws plus one value at 9.

| Call | Exact A² | Exact p | Current | Patched |
| --- | ---: | ---: | ---: | ---: |
| `normal_ad(y)` | 0.60094 | 0.1185 | inf, p = 0 | 0.60094, p = 0.1185 |
| `normal_ad(-y)` | 0.60094 | 0.1185 | 0.60094, p = 0.1185 | 0.60094, p = 0.1185 |
| `anderson_statistic(y, dist=stats.norm, fit=False, params=(0, 1))` | 0.05307 | | inf | 0.05307 |
| `anderson_statistic(y, dist=stats.norm, fit=True)` | 0.58951 | | inf | 0.58951 |
| `normal_ad`, random sample, seed 0 | 0.4432 | 0.287 | inf, p = 0 | 0.4432, p = 0.287 |
| `normal_ad`, random sample, seed 1 | 0.3829 | 0.397 | inf, p = 0 | 0.3829, p = 0.397 |
| `normal_ad`, random sample, seed 2 | 0.4233 | 0.319 | inf, p = 0 | 0.4233, p = 0.319 |
| Squared OLS residuals in `TestDiagnosticG.test_normality` | 25.446 | 0 | inf, p = 0 | 25.446, p = 0 |

Without the extreme value, `normal_ad` of the same quantiles agrees with the exact statistic to about ten significant digits on main. [Baseline output on main](evidence/repro-head.txt) · [Patched output](evidence/repro-patched.txt) · [Release 0.15.0 output](evidence/repro-release-0.15.0.txt)

## Cause and draft fix

`anderson_statistic` computes z = F(y), then sums (2i − 1)/n · (log z_i + log1p(−z_{n+1−i})). For the normal path F is `scipy.stats.norm.cdf`, which returns exactly 1.0 above 8.293, although the upper tail probability there is still about 5.5 × 10⁻¹⁷ and representable. The largest observation then contributes log1p(−1) = −∞ with weight 1/n. Its correct contribution, (1/n) log Φ(−w), is small for large n, so the exact statistic stays finite and can be well inside the acceptance region. The same expression is used for a callable `dist`, with or without fitting. When the assertion that the statistic is infinite was added in 2012, R's `nortest::ad.test` (version 1.0) used the same expression, which also gives Inf for those residuals.

The draft computes log F and log(1 − F) directly with the distribution's `logcdf` and `logsf`, as SciPy's `anderson` has done since 2016 and R's `ad.test` since 2015. An object without these methods keeps the previous computation. The new regression checks the statistic and p-value for `y`, invariance under negation, and the fixed-parameter callable path against the 40-digit reference. The existing `TestDiagnosticG` and `TestDiagnosticGPandas` assertion that the statistic of the squared residuals is infinite is replaced with the exact value, 25.446407492616555. The three affected tests fail on main and pass with the patch. The `statsmodels.stats` test suite finished with **3 failed, 5198 passed, 45 skipped and 1 xfailed** on main with the test changes, the failures being these three, and **5201 passed, 45 skipped and 1 xfailed** with the patch. Ruff check passes on the changed files. [Draft patch and regression](fix.patch) · [Before](evidence/test-head.txt) · [After](evidence/test-patched.txt) · [Suite before](evidence/stats-head.txt) · [Suite after](evidence/stats-patched.txt) · [Commands](evidence/commands.md)

## Upstream status

A December 5, 2026 UTC search of statsmodels issues, pull requests and the history of `_adnorm.py` found no report of an infinite statistic, and no open pull request touching the file. The symptom appeared earlier only as a warning, which was then silenced. [Search results](evidence/upstream-check.txt)

- [Issue #6796](https://github.com/statsmodels/statsmodels/issues/6796) listed `_adnorm.py:70: RuntimeWarning: divide by zero encountered in log1p`, raised by `test_normality`, among test-suite warnings.
- [PR #8887](https://github.com/statsmodels/statsmodels/pull/8887) (2023, for [issue #8879](https://github.com/statsmodels/statsmodels/issues/8879)) wrapped the sum in a filter that ignores that warning and kept the formula.
- [SciPy issue #6306](https://github.com/scipy/scipy/issues/6306) reported `stats.anderson` returning inf for Gumbel samples, and [SciPy PR #6309](https://github.com/scipy/scipy/pull/6309) replaced log(z) + log(1 − z[::-1]) with `logcdf + logsf[::-1]`. The statsmodels module credits "Josef Perktold and Scipy developers" (2011) and keeps the earlier form.
- R `nortest` 1.0-3 (2015) changed `ad.test` to `pnorm(..., log.p = TRUE)`, with the ChangeLog entry "bug fixes for extreme values in ad.test". The `test_normality` references are R `ad.test` outputs.

[Registry review #95](https://github.com/1337isnot1337/scientific-correctness/issues/95)
