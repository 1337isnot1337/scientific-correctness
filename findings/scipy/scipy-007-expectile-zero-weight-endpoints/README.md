# SciPy expectile endpoints include zero-weight observations

`scipy.stats.expectile` uses the minimum or maximum of the entire input at levels 0 and 1, even when those observations have zero weight. This disagrees with its documented interpretation of integer weights as repeat counts.

## Reproduction and reference

Run [reproduce.py](reproduce.py) with NumPy and the SciPy development build installed. The values `[0, 2, 5, 9]` with weights `[0, 1, 2, 0]` represent the expanded sample `[2, 5, 5]`. The limits of the empirical expectile as the level approaches 0 or 1 are the sample minimum and maximum. [Development API documentation](https://scipy.github.io/devdocs/reference/generated/scipy.stats.expectile.html)

| Level | Actual | Expected |
| --- | ---: | ---: |
| `0` | `0.0` | `2.0` |
| `1` | `9.0` | `5.0` |

## Root cause and patch

At level 0 every point at or below the minimum of the weighted sample satisfies the first-order equation. At level 1 every point at or above the maximum satisfies it. With the full unweighted range as the root solver's bracket, the solver can accept a zero-weight observation as the first root. The patch uses the weighted sample's minimum for the lower bracket at level 0 and its maximum for the upper bracket at level 1. It keeps the solver's existing handling of an all-zero weight slice. The regression checks both endpoints alongside an all-zero slice. [Patch](fix.patch)

## Current development validation

Reproduced on SciPy `2.0.0.dev0+git20261204.fcf6e75`, built from the current upstream `main` with Python 3.14.10 and OpenBLAS. Both NumPy regression cases failed before the patch and passed afterward. The combined expectile and Stouffer test selection passed 108 cases, with 20 backend skips. SciPy skips expectile on Array API Strict because this function uses `optimize.elementwise.find_root`. [Pinned development revision](https://github.com/scipy/scipy/commit/fcf6e75c2f0e5ca45b2729184587a55bf355c9a4) · [Current development output](evidence/development.txt) · [Patched output](evidence/patched.txt) · [Before tests](evidence/before-tests.txt) · [After tests](evidence/after-tests.txt)

## Prior reports and attempted fixes

The original enhancement and implementation introduced case weights and the expectile definition. PR #18053 corrected the documented empirical CDF. The later vectorization in PR #24181 retained the unweighted bracket and tested minimum and maximum for unweighted data. The all-masked-slice and weighted-quantile changes cover separate functions or inputs. Searches of public issue and pull request titles, bodies, and comments for `expectile`, zero or integer weights, endpoints, and weighted extrema, plus the relevant reviews and release notes, found no exact report or fix. [Original issue #16985](https://github.com/scipy/scipy/issues/16985) · [Initial PR #17039](https://github.com/scipy/scipy/pull/17039) · [CDF documentation PR #18053](https://github.com/scipy/scipy/pull/18053) · [Vectorization PR #24181](https://github.com/scipy/scipy/pull/24181) · [Tracker search](https://github.com/scipy/scipy/issues?q=expectile)

[Review SCIPY-007](https://github.com/1337isnot1337/scientific-correctness/issues?q=is%3Aissue+SCIPY-007+in%3Atitle) · [Default-branch comparison](../../../prior-art/default-branches.md#scipy-007)
