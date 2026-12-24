# Signed integer bin edges can produce negative histogram probability densities

With a single bin from −100 to 100 and both observations inside it, NumPy returns a probability density of **−0.017857142857142856** when the edges are stored as `int8`. The bin contains all the mass and its width is 200, so its density must be **0.005**. The count is correct. The error occurs during density normalization in `histogram`, `histogram2d`, and `histogramdd`.

Reproduced on December 4, 2026 with the NumPy 2.7.0.dev0 build at upstream main `a595280102bbf157cd583a72df75d3ac9bfc7181`, CPython 3.14.10, Linux x86-64. [Source and environment](evidence/source-verification.txt)

## Reproduction and exact reference

```python
import numpy as np

edges = np.array([-100, 100], dtype=np.int8)
print(np.histogram(edges, bins=edges)[0])                # [2]
print(np.histogram(edges, bins=edges, density=True)[0])  # [-0.01785714]
```

A bin’s density is its fraction of the in-range weight divided by its width, or by its volume in higher dimensions. The final bin includes the rightmost endpoint, so both observations contribute. The examples use exact integer differences and rational arithmetic for the reference. [NumPy’s 1-D definition](https://numpy.org/doc/stable/reference/generated/numpy.histogram.html) · [Multidimensional definition](https://numpy.org/doc/stable/reference/generated/numpy.histogramdd.html)

| Bin | NumPy main | Exact density | Draft patch |
| --- | ---: | ---: | ---: |
| `int8` edges [−100, 100] | −0.017857142857142856 | 1/200 | 0.005 |
| `int16` edges [−30000, 30000] | −0.000180635838150289 | 1/60000 | 0.000016666666666666667 |
| Full signed `int64` range | −1 | 1/(2⁶⁴−1) | 5.421010862427522 × 10⁻²⁰ |
| `int64` edges [2⁶², 2⁶²+1] | 1 | 1 | 1 |
| 2-D bin with widths 200 and 200, both axes `int8` | 0.00031887755102040814 | 1/40000 | 0.000025 |

In the two-dimensional example, both widths acquire a negative sign. Their product is positive, so a sign check misses the error. Integrating the reported density over the true bin area gives about 12.76 for a distribution with total probability 1. [Reproducer](reproduce.py) · [Baseline output](evidence/baseline-output.txt) · [Patched output](evidence/patched-output.txt)

## Cause and proposed change

Both histogram implementations use `np.diff` on the bin edges. NumPy subtracts in the signed input dtype. For `int8`, the mathematically correct width 200 wraps to −56. Converting that result to float preserves the incorrect sign. [One-dimensional normalization](https://github.com/numpy/numpy/blob/a595280102bbf157cd583a72df75d3ac9bfc7181/numpy/lib/_histograms_impl.py#L904-L908) · [Multidimensional widths](https://github.com/numpy/numpy/blob/a595280102bbf157cd583a72df75d3ac9bfc7181/numpy/lib/_histograms_impl.py#L1044-L1048)

The draft reuses NumPy’s existing `_unsigned_subtract` for adjacent signed integer edges. Since the edges are ordered, every difference fits in the unsigned integer of the same width. In particular, it can represent both a full `int64` span and the distance between adjacent large integers. NumPy then converts the width as part of density normalization. Other edge dtypes follow the existing difference calculation. [Patch and regression tests](fix.patch) · [Existing subtraction helper](https://github.com/numpy/numpy/blob/a595280102bbf157cd583a72df75d3ac9bfc7181/numpy/lib/_histograms_impl.py#L339-L364)

## Verification

Six new regressions fail on the original code and pass with the draft. They cover all four signed widths, adjacent `int64` edges above 2⁵³, and two-dimensional densities with one or two overflowing widths. Across the histogram and two-dimensional array test modules, the baseline passed 133 existing tests and the draft passed 139, with one skip in both runs. Ruff 0.16.10 passed on the changed upstream files. [Commands](evidence/commands.md) · [Baseline regressions](evidence/baseline-regressions.txt) · [Patched regressions](evidence/patched-regressions.txt) · [Baseline modules](evidence/baseline-suite.txt) · [Patched modules](evidence/patched-suite.txt)

A separate script assigned observations to bins with Python integers, summed their weights, and divided by exact bin widths using fractions. All 704 bin comparisons passed, including signed and unsigned inputs, both byte orders, unit and unequal weights, and edge-dtype preservation. It also checked one through four wide axes and controls with floating-point and object-valued edges. [Control script](verify-controls.py) · [Control output](evidence/controls.txt)

## Prior art and upstream status

In 2019, Warren Weckesser fixed signed subtraction of an entire data range when NumPy automatically *selected* bin widths. That patch used the same unsigned subtraction helper. The 1.18.0 changelog records the fix. In an earlier change, NumPy preserved integer bin edges above 2⁵³ after conversion to float had collapsed distinct edges. Both precedents inform this patch. [Signed-range report](https://github.com/numpy/numpy/issues/14379) · [Warren Weckesser’s fix](https://github.com/numpy/numpy/pull/14381#issuecomment-542423165) · [Changelog](https://github.com/numpy/numpy/blob/a595280102bbf157cd583a72df75d3ac9bfc7181/doc/changelog/1.18.0-changelog.rst#L319) · [Earlier integer-edge precision fix](https://github.com/numpy/numpy/pull/11023)

The December 4 search covered open and closed issues, PRs and code-review comments, changelogs, commit searches and downstream reports. Issue #9222 involved decreasing unsigned edges and negative counts. Issue #33499 concerns generation of floating-point bin edges. Here the supplied edges are strictly increasing and the counts already agree with the reference. I found no earlier report or fix specifically covering density normalization with these explicit signed edges. Independent review is open in the registry. [Unsigned edge ordering](https://github.com/numpy/numpy/issues/9222) · [Floating-point edge generation](https://github.com/numpy/numpy/issues/33499) · [Dated search results](evidence/prior-art.json) · [Registry review #43](https://github.com/1337isnot1337/scientific-correctness/issues/43)

## Update, December 23, 2026

tomfc23 opened NumPy PR #33592 for the same signed overflow on December 5. It was closed without merging, and the error remains on the December 19 nightly (`46adbee`). [Upstream PR](https://github.com/numpy/numpy/pull/33592) · [Review record](../../../archive/review-2026-12-23/README.md#upstream-reports-since-december-3)
