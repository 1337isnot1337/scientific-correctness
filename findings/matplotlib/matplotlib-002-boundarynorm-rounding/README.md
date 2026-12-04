# Matplotlib BoundaryNorm rounds exact color indices down by one

Matplotlib main at `8737c377dd8dd665a3ef08c5712cd1889a99b831`
assigns index 254 to the last bin of a 26-bin normalization
with a 256-color palette. The documented mapping gives 255.
The compiled development wheel was
`0.1.0.dev1+unknown.g8737c377d` on CPython 3.12 with NumPy 2.5.5.
[Pinned source](https://github.com/matplotlib/matplotlib/blob/8737c377dd8dd665a3ef08c5712cd1889a99b831/lib/matplotlib/colors.py#L3308-L3322) · [Main verification](../matplotlib-001-boundarynorm-large-palette/evidence/current-main.tsv)

## Reproduce

```python
import numpy as np
from matplotlib.colors import BoundaryNorm

print(BoundaryNorm(np.arange(27), 256)(25.5))
print(BoundaryNorm(np.arange(107), 256)(21.5))
```

The documented linear interpolation maps bins `0` through
`B - 1` onto palette indices `0` through `255`. For bin 25
of 26 bins, the exact interpolated index is `255 * 25 / 25 = 255`.
For interior bin 21 of 106, it is `255 * 21 / 105 = 51`.
The reproducer calculates both values with exact fractions.
[BoundaryNorm API](https://matplotlib.org/stable/api/_as_gen/matplotlib.colors.BoundaryNorm.html)

| Input | Unpatched main | Exact and patched indices |
| --- | ---: | ---: |
| 26 bins, value `25.5` | 254 | 255 |
| 106 bins, value `21.5` | 50 | 51 |
| 106 bins, value `105.5` | 254 | 255 |

[Reproducer](reproduce.py) · [Unpatched output](evidence/before.txt) · [Patched output](evidence/after.txt)

## Root cause and patch

The remapping divides in floating point before multiplying
by the original bin index. For 26 bins, binary64 evaluates
`(255 / 25) * 25` as `254.99999999999997`. The integer cast
then truncates it to 254. The same error can affect interior indices.

The draft multiplies the two integers first and uses integer
division last. This computes the exact floor of the documented
linear mapping for in-range values. [Patch](fix.patch)

## Prior art and verification

The review of documentation PR #31219 discusses possible rounding
at categorical boundaries and tick placement. Colorbar PR #17453
addresses which values are included at the specified boundaries.
PR #17830 fixes the one-bin division case. I found no reproducer
or fix for the color-index interpolation error in the tracker,
review comments, cross-repository searches, or release notes.
[Documentation review](https://github.com/matplotlib/matplotlib/pull/31219#discussion_r2890870239) · [Colorbar PR](https://github.com/matplotlib/matplotlib/pull/17453) · [Single-bin fix](https://github.com/matplotlib/matplotlib/pull/17830) · [Search log](evidence/search-github.txt)

Both new regressions failed on main and passed with the patch.
The full color module had 330 passes and one skip. The test
harness warned about the system FreeType version. The patch
applies cleanly to the recorded main commit.
[Failing tests](evidence/regression-before.txt) · [Patched suite](evidence/color-tests.txt)

The two Matplotlib drafts edit adjacent lines. I reconciled
their changes in a scratch copy and ran the combined color
suite. It reported 334 passes and one skip. [Combined suite](evidence/combined-color-tests.txt)

The draft is local and has received no human review.

[Review MATPLOTLIB-002](https://github.com/1337isnot1337/scientific-correctness/issues?q=is%3Aissue+MATPLOTLIB-002+in%3Atitle) · [Default-branch comparison](../../../prior-art/default-branches.md#matplotlib-002)
