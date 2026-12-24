# statsmodels reuses stale study confidence intervals

`CombineResults.conf_int_samples` can silently return normal intervals when the caller supplies sample sizes and requests Student’s t intervals. A routine way to trigger this is to display a meta-analysis summary first and then supply study-level sample sizes.

## Reproduction

Run `python reproduce.py` in an environment with statsmodels and SciPy. The example combines estimates `[0.2, 0.5, 0.8]` with variances `[0.04, 0.04, 0.04]`, displays the summary with `use_t=True`, then calls `conf_int_samples(use_t=True, nobs=[8, 12, 20])` with `nobs` supplied as an array.

| Study size | Actual after displaying the summary | Expected 95% Student’s t interval |
| ---: | --- | --- |
| 8 | `[-0.19199280, 0.59199280]` | `[-0.27292485, 0.67292485]` |
| 12 | `[0.10800720, 0.89199280]` | `[0.05980297, 0.94019703]` |
| 20 | `[0.40800720, 1.19199280]` | `[0.38139519, 1.21860481]` |

The reference is `effect ± sqrt(variance) * t.ppf(0.975, nobs - 1)`. Supplying the sample sizes on a fresh results object also gives those intervals. [statsmodels development method documentation](https://www.statsmodels.org/dev/generated/statsmodels.stats.meta_analysis.CombineResults.conf_int_samples.html) · [SciPy Student’s t quantile](https://docs.scipy.org/doc/scipy/reference/generated/scipy.stats.t.html)

## Root cause and patch

The summary lacks study sizes, so it warns and stores the normal fallback under `(alpha, True)`. A later call hits the cache before examining `nobs` or `ci_func`. The same lookup can suppress an explicitly supplied callback or reuse intervals calculated from earlier study sizes.

The patch checks the cache only when neither argument is supplied. It resolves `use_t=None` before consulting the cache, so subsequent summaries can reuse freshly computed intervals under the model’s default. The regression tests cover the normal fallback, two consecutive sets of study sizes, the resulting summary, and callback precedence. The repository requires a PR number for the release-note fragment. [Patch](fix.patch)

## Current development validation

Reproduced on [upstream `main` at `64d1362e2`](https://github.com/statsmodels/statsmodels/commit/64d1362e2ddc1519d11aad0eb9f17fb6fd00d677). The editable development build used Python 3.14.10, NumPy 2.5.5, and SciPy 1.18.1. Its version label starts with `0.1.dev1+g64d1362e2` because the checkout is shallow.

Both new tests failed before the patch. All 61 tests in `statsmodels/stats/tests/test_meta.py` passed after it, and `ruff check .` passed. [Current development output](evidence/development.txt) · [Development failures](evidence/before-tests.txt) · [Patched output](evidence/patched.txt) · [Passing test log](evidence/after-tests.txt)

## Prior reports and attempted fixes

The implementer documented the call-order workaround in April 2020. They advised supplying study intervals via `conf_int_samples` before calling `summary_frame`, because the results object lacks study-level information. The accompanying commit introduced the lookup that makes the reverse order fail. The open follow-up raises the larger need to retain individual-study metadata. These records establish prior awareness of the limitation and workaround. I found no report or proposed fix that demonstrated an already-cached interval silently overriding a subsequently supplied `nobs` or `ci_func`. [Original PR discussion](https://github.com/statsmodels/statsmodels/pull/6632#issuecomment-612077838) · [Implementation commit](https://github.com/statsmodels/statsmodels/commit/3eb95fce8f) · [Open tracking issue #6873](https://github.com/statsmodels/statsmodels/issues/6873)

The December 3, 2026 search included issue and PR bodies and comments, relevant inline reviews, path-specific commit history, release notes, and upcoming fragments. An exact `conf_int_samples` search returned PR #6632 and issue #6873. Exact `cache_ci` and `ci_sample_distr` searches returned zero records. The broader meta-analysis and summary searches surfaced development discussions and forest plot options. [Tracker results](../../../prior-art/tracker-queries.json)

## Update, December 23, 2026

statsmodels fixed this on December 11. In PR #11460, nilparra-dev recomputes the study intervals when `nobs` or `ci_func` is supplied. On main `20eb31a52` the reproducer prints the expected intervals, and the two tests in this record pass without the draft. The latest release, 0.15.0, is still affected. [Merged fix](https://github.com/statsmodels/statsmodels/pull/11460) · [Review record](../../../archive/review-2026-12-23/README.md#audited-records-on-december-23)

[Review STATSMODELS-002](https://github.com/1337isnot1337/scientific-correctness/issues/35) · [Default-branch comparison](../../../prior-art/default-branches.md#statsmodels-002)
