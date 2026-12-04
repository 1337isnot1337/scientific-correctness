# pandas rank correlation loses the order of large integers

`Series.corr` and `DataFrame.corr` can turn distinct 64-bit integers into ties before calculating Spearman or Kendall correlation. Integer timestamps and sequence counters can have small increments even when their absolute values are too large for float64 to represent exactly.

## Reproduction and reference

Run [reproduce.py](reproduce.py) with the pandas development build and SciPy installed. The two Series have the same strict order, so their Spearman and Kendall coefficients are `1`. In the DataFrame, the two columns have opposite strict orders, so both coefficients are `-1`. These results follow from the ranks and concordance counts without floating-point conversion. [Pinned Series implementation](https://github.com/pandas-dev/pandas/blob/4e25e60b8bf6b16f6c871a757c8b6d55f54f8629/pandas/core/series.py#L3068) · [Pinned DataFrame implementation](https://github.com/pandas-dev/pandas/blob/4e25e60b8bf6b16f6c871a757c8b6d55f54f8629/pandas/core/frame.py#L16598)

| API and method | Actual | Expected |
| --- | ---: | ---: |
| `Series.corr`, Spearman | `NaN` | `1.0` |
| `Series.corr`, Kendall | `NaN` | `1.0` |
| `DataFrame.corr`, Spearman | `-0.8660254037844387` | `-1.0` |
| `DataFrame.corr`, Kendall | `-0.8164965809277261` | `-1.0` |

## Root cause and patch

Both APIs coerce their inputs to float64 before dispatching by method. In the Series example the first input becomes constant. In the DataFrame example, `2**53 + 1` rounds to `2**53` and creates a spurious tie. The patch replaces susceptible integer inputs with sorted codes, derived from their original integer values. The codes preserve ordering, ties, and missingness, which preserves the result after pairwise filtering. The local draft applies to `Series.corr` and `DataFrame.corr`, including signed and nullable unsigned integers. [Patch](fix.patch)

## Current development validation

Reproduced on a native editable build of current `main` under Python 3.14.10. The shallow build reports `0+untagged.1.g4e25e60.dirty` with the local regression present. All six new regression cases failed before the implementation change. The patched Series and DataFrame covariance and correlation suites passed 126 tests, with two skips. Ruff and the Git whitespace check passed. This is a local Codex-assisted draft. [Pinned development revision](https://github.com/pandas-dev/pandas/commit/4e25e60b8bf6b16f6c871a757c8b6d55f54f8629) · [Current development output](evidence/development.txt) · [Patched output](evidence/patched.txt) · [Before tests](evidence/before-tests.txt) · [After tests](evidence/after-tests.txt)

## Prior reports and attempted fixes

PR #49032 proposed a fix for `corrwith` rank assignment with true ties. It went stale unmerged after the change that caused that regression was reverted in PR #49140. Issue #59652 reported inaccurate Pearson correlation after arithmetic on nearly constant floating-point values. The development changelog also lists the recent Kendall performance work. Tracker searches for Spearman or Kendall with large integers, int64, precision, coercion, and the `2**53` boundary found no matching report or fix for distinct integer values becoming ties. [Tie-handling PR #49032](https://github.com/pandas-dev/pandas/pull/49032) · [Revert PR #49140](https://github.com/pandas-dev/pandas/pull/49140) · [Pearson issue #59652](https://github.com/pandas-dev/pandas/issues/59652) · [Kendall performance issue #28329](https://github.com/pandas-dev/pandas/issues/28329)

[Review PANDAS-003](https://github.com/1337isnot1337/scientific-correctness/issues/18) · [Default-branch comparison](../../../prior-art/default-branches.md#pandas-003)
