# NumPy’s masked average returns an incorrect count

`numpy.ma.average(a, returned=True)` can return `inf` as the total weight of an unweighted float16 array. The average itself can be correct. Recombining tile averages using their returned counts then gives an invalid result. A second symptom of the same count calculation appears when keeping a reduced dimension for row-wise operations.

## Reproduction

Run `python reproduce.py` with NumPy installed. The first example uses a 256 × 256 tile filled with the exactly representable float16 value `0.5`. Every element carries unit weight, so the exact sum of weights is `256 * 256 = 65,536`. The second example averages two rows with one masked element in the second row and uses `axis=1, returned=True, keepdims=True`.

| Input | Actual output | Expected output |
| --- | --- | --- |
| Float16 tile | Mean `0.5`, count `inf` in float16, overflow warning | Mean `0.5`, count `65536.0` in float64 |
| Two masked rows | `ValueError` broadcasting count shape `(2,)` to `(2, 1)` | Means `[[2.0], [5.0]]`, counts `[[3.0], [2.0]]` |

The expected row counts follow directly from the mask. The API specifies unit weights when `weights=None`, a float64 sum of weights, and the retention of reduced dimensions when `keepdims=True`. [NumPy development method documentation](https://numpy.org/devdocs/reference/generated/numpy.ma.average.html)

## Root cause and patch

The unweighted branch casts `a.count(axis)` to the mean’s dtype and drops `keepdims`. The float16 cast overflows for the tile, and dropping `keepdims` leaves a count that can fail the final broadcast. The patch computes counts only when requested, passes the same `keepdims` option as the mean, and converts the effective count to float64. The change applies to the unweighted branch. Both symptoms have regression tests. [Patch](fix.patch)

## Current development validation

Reproduced on a native editable build of [upstream `main` at `a59528010`](https://github.com/numpy/numpy/commit/a595280102bbf157cd583a72df75d3ac9bfc7181), using Python 3.14.10 and system BLAS/LAPACK. The built NumPy identified itself as `2.7.0.dev0+git20261204.a595280` and reported the full upstream SHA.

Both new tests failed before the patch. The full `numpy.ma` suite passed with 4,445 passing tests and two expected failures, with runtime warnings treated as errors. [Current development output](evidence/native-development.txt) · [Patched output](evidence/native-patched.txt) · [Before tests](evidence/native-before-tests.txt) · [After tests](evidence/native-after-tests.txt)

## Prior reports and attempted fixes

Issue #21850 reported a `keepdims` broadcasting error with explicitly supplied weights. The merged fix added `keepdims` to the explicit weight sum in both `np.average` and `np.ma.average`. The unweighted branch continued to compute `a.count(axis)` without `keepdims`. This is an adjacent earlier fix in the same function. [Original issue #21850](https://github.com/numpy/numpy/issues/21850) · [Merged fix #21851](https://github.com/numpy/numpy/pull/21851/files) · [Backport #21868](https://github.com/numpy/numpy/pull/21868)

Open PR #14668 proposes changes to output dtypes and masked weights. Its discussions mention float16 precision for `mean` and `var`. Its current diff leaves the unweighted count cast in place and proposes a final cast of the returned count to the average’s dtype. Neither change would recover a finite float16 count of 65,536. The draft here follows the current documentation’s float64 contract for the unweighted count. [Open PR #14668 and its diff](https://github.com/numpy/numpy/pull/14668/files)

The December 3, 2026 search covered tracker bodies and comments, relevant inline reviews, path-specific commit history, and release notes. `ma.average` plus `float16` returned only PR #14668. `ma.average` plus `overflow` returned zero results. The file history recovered #21851, which the exact `ma.average` and `keepdims` tracker query missed. Broader float16 searches found reports of overflow in `mean` and `nanmean` reductions. I found no public report or patch for either unweighted count failure. [Mean #7930](https://github.com/numpy/numpy/issues/7930) · [Nanmean #23075](https://github.com/numpy/numpy/issues/23075) · [Masked weights #10438](https://github.com/numpy/numpy/issues/10438) · [NaN weights #20375](https://github.com/numpy/numpy/issues/20375) · [Tracker results](../../../prior-art/tracker-queries.json)

[Review NUMPY-003](https://github.com/1337isnot1337/scientific-correctness/issues?q=is%3Aissue+NUMPY-003+in%3Atitle) · [Default-branch comparison](../../../prior-art/default-branches.md#numpy-003)
