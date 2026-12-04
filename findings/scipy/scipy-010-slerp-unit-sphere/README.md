# SciPy spherical interpolation accepts coincident points outside the unit sphere

`scipy.spatial.geometric_slerp((2, 0), (2, 0), [0, 0.5, 1])` returns three copies of `(2, 0)`. Every returned point has radius 2. The function documents a unit-radius path and a `ValueError` for either endpoint outside the unit sphere. Passing the same off-sphere start with a different end already raises that error. This is a validation failure with a silent numerical result. [Public API](https://docs.scipy.org/doc/scipy/reference/generated/scipy.spatial.geometric_slerp.html) · [Contract at the tested revision](https://github.com/scipy/scipy/blob/5d9605d01d086dbaa1f41f48636f39adabca85af/scipy/spatial/_geometric_slerp.py#L43-L82)

## Reproduction and reference

```python
from scipy.spatial import geometric_slerp

print(geometric_slerp([2, 0], [2, 0], [0, 0.5, 1]).tolist())
# [[2.0, 0.0], [2.0, 0.0], [2.0, 0.0]]
```

A point on the unit circle satisfies `x² + y² = 1`. The squared radius is 4 for `(2, 0)` and 0 for the origin. A unit-circle path cannot contain either point at its endpoints. The geometry and documented exception give an exact reference for these inputs.

| Start and end | Expected | Baseline | Draft |
| --- | --- | --- | --- |
| Both `(2, 0)` | `ValueError` | Radii 2, 2, 2 | `ValueError` |
| Both `(0, 0)` | `ValueError` | Radii 0, 0, 0 | `ValueError` |
| `(2, 0)` to `(1, 0)` | `ValueError` | `ValueError` | `ValueError` |
| Both `(0.6, 0.8)` | Constant unit-radius path | Same point three times | Same point three times |
| `(1, 0)` to `(0, 1)` | Unit-radius quarter circle | Midpoint ≈ (0.7071, 0.7071) | Midpoint ≈ (0.7071, 0.7071) |

The example uses the Python standard library to measure the distance of each returned point from the origin. [Runnable example](reproduce.py) · [Baseline output](evidence/baseline-output.txt) · [Patched output](evidence/patched-output.txt)

## Cause and draft fix

The coincident-endpoint shortcut repeats the start point and returns before either endpoint reaches the radius check. The draft moves the existing shortcut below that check. Two regression cases extend the existing unit-sphere validation test to include equal endpoints. [Pinned implementation](https://github.com/scipy/scipy/blob/5d9605d01d086dbaa1f41f48636f39adabca85af/scipy/spatial/_geometric_slerp.py#L218-L230) · [Draft patch and tests](fix.patch)

On December 4, 2026, SciPy’s default branch was `5d9605d01d086dbaa1f41f48636f39adabca85af`. Independent installation directories used a native build of that revision, CPython 3.14.10, NumPy 2.5.5 and Array API Strict 2.6.1. Each of the two new inputs failed on both backends before the fix. The spherical interpolation and spherical Voronoi test modules went from **4 failed, 300 passed, 1 skipped** to **304 passed, 1 skipped**. [Baseline tests](evidence/baseline-tests.txt) · [Patched tests](evidence/patched-tests.txt) · [Replay instructions](evidence/commands.md)

## Prior art and upstream status

The original implementation already returned early for identical endpoints. During its review, Nikolay Mayorov discussed normalizing the inputs or checking their norms. Tyler Reddy recorded moving the norm check before the tolerance checks. The merged implementation still tests endpoint equality first. [Original implementation](https://github.com/scipy/scipy/blob/837df49f6fa3e940210dce456f7a86ddf515f00c/scipy/spatial/_geometric_slerp.py#L187-L196) · [Review of normalization and check order](https://github.com/scipy/scipy/pull/10380#discussion_r336794418) · [Author’s follow-up](https://github.com/scipy/scipy/pull/10380#discussion_r352308558)

PR #14173 fixed the return type for coincident endpoints and tested the shape using points of unit radius. Issue #14465 and PR #14478 addressed the dimension of the interpolation parameter. SciPy’s 1.8.0 and 1.7.2 release notes record those changes. The December 2026 Array API conversion retained the early return. [Coincident-endpoint fix](https://github.com/scipy/scipy/pull/14173) · [1.8.0 release notes](https://github.com/scipy/scipy/blob/5d9605d01d086dbaa1f41f48636f39adabca85af/doc/source/release/1.8.0-notes.rst#L605) · [Interpolation-parameter fix](https://github.com/scipy/scipy/pull/14478) · [1.7.2 release notes](https://github.com/scipy/scipy/blob/5d9605d01d086dbaa1f41f48636f39adabca85af/doc/source/release/1.7.2-notes.rst#L57) · [Array API conversion](https://github.com/scipy/scipy/pull/26973)

The December 4 search covered open and closed issues and PRs, review comments, file history, release notes and downstream reports. I found no earlier report specifically identifying equal off-sphere endpoints bypassing validation. Independent review is open in the registry. [Search record](evidence/prior-art.json) · [Review issue #46](https://github.com/1337isnot1337/scientific-correctness/issues/46)
