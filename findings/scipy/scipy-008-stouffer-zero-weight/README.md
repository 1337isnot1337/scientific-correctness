# SciPy’s weighted Stouffer test returns NaN for a zero-weight endpoint

`scipy.stats.combine_pvalues` returns `NaN` for both the statistic and the combined p-value when a p-value of exactly 0 or 1 has weight zero. This affects analyses that retain all studies in an array and use zero weights to exclude some of them.

## Reproduction

Run `python reproduce.py` with SciPy installed. The test combines `[0.0, 0.05]` with `method="stouffer"` and `weights=[0, 1]`, then repeats the calculation with `[1.0, 0.05]`.

| Zero-weight p-value | Actual statistic and p-value | Expected statistic and p-value |
| ---: | --- | --- |
| `0.0` | `(nan, nan)` and a `RuntimeWarning` | `(1.64485362695147, 0.05)` |
| `1.0` | `(nan, nan)` and a `RuntimeWarning` | `(1.64485362695147, 0.05)` |

The weighted statistic is the sum of the weighted normal scores over the included studies, divided by the Euclidean norm of their weights. The sole included score is `NormalDist().inv_cdf(0.95)`, whose upper-tail probability is 0.05. [SciPy development method documentation and references](https://scipy.github.io/devdocs/reference/generated/scipy.stats.combine_pvalues.html)

## Root cause and patch

The inverse normal survival function returns positive or negative infinity at the endpoints. Multiplying either infinity by zero produces `NaN`, which contaminates the sum. The patch gives a zero-weight endpoint the neutral input `0.5` before the inverse survival function. The selected score is exactly zero. Both endpoints have regression tests. An analysis with no nonzero weight still has a zero denominator. [Patch](fix.patch)

## Current development validation

Reproduced on a native editable build of [upstream `main` at `fcf6e75c2`](https://github.com/scipy/scipy/commit/fcf6e75c2f0e5ca45b2729184587a55bf355c9a4) with Python 3.14.10 and OpenBLAS. The built SciPy identified itself as `2.0.0.dev0+git20261204.fcf6e75` and reported the full upstream SHA.

Both endpoint cases failed on NumPy and Array API Strict before the patch, for four expected failures. All 88 `TestCombinePvalues` cases passed across those two backends with runtime warnings treated as errors. An additional MArray check using NumPy-backed arrays verified that a masked term and a zero-weight endpoint are both excluded. [Current development output](evidence/native-development.txt) · [Patched output](evidence/native-patched.txt) · [Before tests](evidence/native-before-tests.txt) · [After tests](evidence/native-after-tests.txt) · [MArray check](evidence/marray-check.txt)

## Prior reports and attempted fixes

SciPy issue #8506 reported Stouffer’s infinite normal score for an endpoint with ordinary nonzero weight. Its discussion also recorded `NaN` when both `0` and `1` contribute conflicting infinite scores, and considered that behavior a consequence of the test. Here the endpoint has zero weight, so it carries no information and must contribute zero. The historical discussion never tests that case. [Issue #8506 and the endpoint discussion](https://github.com/scipy/scipy/issues/8506#issuecomment-370056236)

PR #3109 introduced weighted Stouffer. Later PRs added Array API support, changed axis handling, and updated tests against R. Their changes retained the weighted dot product and did not add a zero-weight endpoint case. The December 3, 2026 tracker search for `stouffer` plus `zero weight` returned just a discussion in the frequency-weighted quantile PR. A search of release notes and the relevant file history found no change that resolves the reported case. [Introduction #3109](https://github.com/scipy/scipy/pull/3109) · [Array API #20900](https://github.com/scipy/scipy/pull/20900) · [Test updates #20934](https://github.com/scipy/scipy/pull/20934) · [Axis fix #21109](https://github.com/scipy/scipy/pull/21109) · [Tracker results](../../../prior-art/tracker-queries.json)

[Review SCIPY-008](https://github.com/1337isnot1337/scientific-correctness/issues/30) · [Default-branch comparison](../../../prior-art/default-branches.md#scipy-008)

## Supplemental investigation

The Stouffer study also tests invariance under a common weight scale and compares the proposed changes across array backends. [Reproduction and draft patch](supplemental/scipy-stouffer-weight-scale/README.md)
