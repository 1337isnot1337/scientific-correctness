# Matplotlib drops small weighted complementary ECDF probabilities

`Axes.ecdf(..., complementary=True)` can plot a probability of zero for a weighted sample whose exact tail probability is positive and representable in floating point. The affected part of the curve can disappear from a plot with a logarithmic probability axis.

## Reproduction and reference

Run [reproduce.py](reproduce.py) with the Matplotlib development build installed. It reads the coordinates from the returned `Line2D`. Observations `[2, 1, 1]` with weights `[1, 10**20, 1]` give `P(X > 1) = 1 / (10**20 + 2)`, computed independently with `fractions.Fraction`. [Pinned ECDF implementation and API documentation](https://github.com/matplotlib/matplotlib/blob/8737c377dd8dd665a3ef08c5712cd1889a99b831/lib/matplotlib/axes/_axes.py#L8051)

| Probability at `x = 1` | Value |
| --- | ---: |
| Actual complementary ECDF | `0.0` |
| Exact reference, rounded to float | `1e-20` |

## Root cause and patch

The forward weighted CDF rounds to `1.0` at the first distinct value. Subtracting it from `1` erases the remaining mass. The patch sums the weights to the right of each value before normalizing, and uses exact integer counts before division for uniform weights. The regression checks both plot orientations, with and without compression of tied observations. [Patch](fix.patch)

## Current development validation

Reproduced on a native editable build of current `main` under Python 3.14.10. The shallow checkout reports `0.1.0.dev1+unknown.g8737c377d`. All four new regression cases failed before the patch, and all six ECDF tests passed after it. The build used system FreeType 2.15.0, which differs from Matplotlib's pinned image-test version 2.14.3. This verification covered the ECDF tests, including the existing figure comparison. [Pinned development revision](https://github.com/matplotlib/matplotlib/commit/8737c377dd8dd665a3ef08c5712cd1889a99b831) · [Current development output](evidence/development.txt) · [Patched output](evidence/patched.txt) · [Before tests](evidence/before-tests.txt) · [After tests](evidence/after-tests.txt)

**Audit, December 4, 2026.** The draft used `np.cumulative_sum(..., include_initial=True)`, which first appeared in NumPy 2.1. Matplotlib supports NumPy 2.0, so the patch now builds the same right-tail sums with `np.cumsum` and a leading zero. On the nightly build the four regressions failed before and passed after, the six ECDF tests passed, and `test_axes.py` passed 927 tests with 18 skips. [Audit record](../../../archive/audit-2026-12-04/README.md#matplotlib-003)

## Prior reports and attempted fixes

The original ECDF feature discussion included sample code that subtracted the cumulative probability from one. It also discussed ensuring exact endpoints for the unweighted CDF. PR #24728 adopted the complementary calculation and the feature was announced in the 3.8 changelog. Searches of public issue and pull request titles, bodies, and comments for ECDF with complementary probabilities, weighted tails, cancellation, and precision found no matching report or fix. [Original feature discussion #16561](https://github.com/matplotlib/matplotlib/issues/16561#issuecomment-589146846) · [Implementation PR #24728](https://github.com/matplotlib/matplotlib/pull/24728) · [Pinned changelog](https://github.com/matplotlib/matplotlib/blob/8737c377dd8dd665a3ef08c5712cd1889a99b831/doc/release/prev_whats_new/whats_new_3.8.0.rst#L117)

[Review MATPLOTLIB-003](https://github.com/1337isnot1337/scientific-correctness/issues/10) · [Default-branch comparison](../../../prior-art/default-branches.md#matplotlib-003)
