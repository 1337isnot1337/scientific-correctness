# Matplotlib BoundaryNorm wraps indices for large colormaps

Matplotlib main at `8737c377dd8dd665a3ef08c5712cd1889a99b831`
maps an in-range value to the under-range color in a 65,536-entry
colormap when `ncolors` is a NumPy integer. The same input with a
Python integer raises `OverflowError`. The compiled development build
identifies itself as `0.1.0.dev1+unknown.g8737c377d` from the shallow
checkout. It ran with CPython 3.12 and NumPy 2.5.5.
[Pinned source](https://github.com/matplotlib/matplotlib/blob/8737c377dd8dd665a3ef08c5712cd1889a99b831/lib/matplotlib/colors.py#L3285-L3326) · [Main verification](evidence/current-main.tsv) · [Wheel build](evidence/build.log)

## Reproduce

```python
import numpy as np
from matplotlib.colors import BoundaryNorm

values = [-0.5, 0.5, 1.5, 2.5]
print(BoundaryNorm([0, 1, 2], np.int64(65536))(values))
```

The two interior bins should use the first and last palette entries,
`0` and `65535`. The default lower and upper sentinels should be
`-1` and `65536`. An actual black-to-white palette with red
under-range and blue over-range colors confirms the visible effect.
On main, the value `1.5` appears red and `2.5` appears black instead
of white and blue, respectively.
[BoundaryNorm API](https://matplotlib.org/stable/api/_as_gen/matplotlib.colors.BoundaryNorm.html)

| Input | Unpatched main | Expected and patched |
| --- | --- | --- |
| NumPy integer count, `clip=False` | `[-1, 0, -1, 0]` | `[-1, 0, 65535, 65536]` |
| NumPy integer count, `clip=True` | `[0, 0, -1, -1]` | `[0, 0, 65535, 65535]` |
| Python integer count, `clip=False` | `OverflowError` | `[-1, 0, 65535, 65536]` |
| Python integer count, `clip=True` | `OverflowError` | `[0, 0, 65535, 65535]` |

[Reproducer](reproduce.py) · [Unpatched indices and RGBA](evidence/before.txt) · [Patched indices and RGBA](evidence/after.txt)

## Root cause and patch

`BoundaryNorm` unconditionally casts the region indices to
`int16`, whose maximum is 32,767. The cast wraps 65,535 to
`-1`. Assigning the upper sentinel then either wraps again
or raises, depending on whether the input count is a NumPy or
Python integer. The draft uses `int16` when the largest output
index fits and `intp` for wider palettes. It updates the
documented array return dtype accordingly. [Patch](fix.patch)

## Prior art and verification

Issue #1258 previously reported an `int16` in-place multiplication
casting error. PR #17830 fixed interpolation when there is one
bin. PR #31967 fixed uint8 overflow in cursor formatting for
`NoNorm`. I found no issue, PR, or release note for the
`BoundaryNorm` index overflow with a large colormap in the
sources searched.
[Dtype regression](https://github.com/matplotlib/matplotlib/issues/1258) · [Single-bin fix](https://github.com/matplotlib/matplotlib/pull/17830) · [Cursor formatting fix](https://github.com/matplotlib/matplotlib/pull/31967) · [Search log](evidence/boundary-norm-prior-art.txt)

Four new regression cases failed on main and passed with the
patch. The full color module had 332 passes and one skip. This
build used system FreeType 2.15.0, and the test harness warned
that it normally expects 2.14.3. The patch applies cleanly to
the recorded commit. [Failing tests](evidence/regression-before.txt) · [Patched suite](evidence/color-tests.txt)

The draft is local and has received no human review.

[Review MATPLOTLIB-001](https://github.com/1337isnot1337/scientific-correctness/issues?q=is%3Aissue+MATPLOTLIB-001+in%3Atitle) · [Default-branch comparison](../../../prior-art/default-branches.md#matplotlib-001)
