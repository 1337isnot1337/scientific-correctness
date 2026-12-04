# Dask returns Pearson correlation coefficients outside the documented bounds

`dask.array.corrcoef` can return `1.0000000000000002` or `-1.0000000000000002` for exactly correlated or anticorrelated data. A downstream inverse cosine then returns `NaN` with a domain warning. Dask’s current development documentation describes clipping the real and imaginary parts to `[-1, 1]`. [Development API](https://docs.dask.org/en/latest/generated/dask.array.corrcoef.html)

## Reproduction and reference

Run `python reproduce.py` with Dask and NumPy installed. The two real variables have values `[0, 3]` and `[0, -3]`, so their correlation is exactly `-1` and each self-correlation is `1`. The complex example uses `[0, 3]` and `[0, 3i]`, yielding off-diagonal coefficients of `-i` and `i`. `numpy.corrcoef` gives the same exact matrices in these two examples.

| Quantity | Actual Dask | NumPy and analytic reference |
| --- | --- | --- |
| Real diagonal | `1.0000000000000002` | `1` |
| Real off-diagonal | `-1.0000000000000002` | `-1` |
| Complex off-diagonal | `±1.0000000000000002j` | `±1j` |
| `arccos` of real self-correlation | `NaN` with `RuntimeWarning` | `0` |

## Root cause and patch

The two divisions by the standard deviations round past the endpoint, and the implementation returns their result without clipping. The patch clips each real component and, for complex arrays, each imaginary component in the computed blocks. The clipping runs lazily and copies the block before writing it. Complex clipping follows NumPy’s component-wise rule. It does not impose a bound on the complex modulus. [Patch](fix.patch)

## Current development validation

Reproduced on an editable install of [upstream `main` at `62beea4a7`](https://github.com/dask/dask/commit/62beea4a7024b1ff384ddd8901c14463de45288d), under Python 3.14.10 and NumPy 2.5.5. The shallow checkout reports `0.0.post1+g62beea4a7`. Both regression cases failed before the patch. All seven covariance and correlation tests selected from `test_routines.py` passed afterward. Ruff passed on both changed files. [Current development output](evidence/development.txt) · [Patched output](evidence/patched.txt) · [Before tests](evidence/before-tests.txt) · [After tests](evidence/after-tests.txt)

## Prior reports and attempted fixes

The December 3, 2026 tracker search covered `corrcoef` with clipping, rounding, complex values, and values greater than one. The NumPy compatibility checklist lists `corrcoef`, and an older PR reorganized its imports. Issue #12066 and merged PR #12079 concern one-row shape handling with `rowvar=False`. Their fix does not clip correlation coefficients. I found no matching issue or change in the tracker, file history, or changelog for the endpoint overshoot. [Compatibility checklist #2911](https://github.com/dask/dask/issues/2911) · [Imports PR #4030](https://github.com/dask/dask/pull/4030) · [Shape issue #12066](https://github.com/dask/dask/issues/12066) · [Shape fix #12079](https://github.com/dask/dask/pull/12079)

[Review DASK-001](https://github.com/1337isnot1337/scientific-correctness/issues?q=is%3Aissue+DASK-001+in%3Atitle) · [Default-branch comparison](../../../prior-art/default-branches.md#dask-001)
