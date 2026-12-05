# SCIPY-024 · Nanosecond timestamps can have a median absolute deviation of 0 or 128 ns when the answer is 1 ns

Adding a common origin to every timestamp preserves their spread. With three consecutive integer nanoseconds, SciPy reports a median absolute deviation (MAD) of 1 ns when the readings start at zero and 0 ns when they start at midnight on December 5, 2026 UTC. Another sample at the same origin produces 128 ns when the exact result is also 1 ns. Both failures affect signed and unsigned 64-bit NumPy integers.

```python
import numpy as np
from scipy.stats import median_abs_deviation

epoch = 1_796_428_800_000_000_000
for offsets in ([0, 1, 2], [0, 128, 129, 130]):
    t = epoch + np.array(offsets, dtype=np.int64)
    print(median_abs_deviation(t), median_abs_deviation(t - epoch))
# 0.0   1.0
# 128.0 1.0
```

| Sample offsets (ns) | Exact median offset (ns) | Exact absolute deviations (ns) | Expected MAD | SciPy 1.18.1 and development `79534f6` | Draft |
| --- | ---: | --- | ---: | ---: | ---: |
| 0, 1, 2 | 1 | 1, 0, 1 | 1 | 0 | 1 |
| 0, 128, 129, 130 | 128.5 | 128.5, 0.5, 0.5, 1.5 | 1 | 128 | 1 |

SciPy computes the center as a floating-point median, then subtracts it from the observations. At this epoch, adjacent binary64 coordinates are 256 ns apart. Distinct readings can therefore become equal, and ones on opposite sides of a rounding boundary can appear farther apart. This can happen even if the center itself is exactly representable. The function documents a floating-point *output* for integer inputs. In both examples the final MAD is exactly representable. [Definition and supported inputs](https://docs.scipy.org/doc/scipy/reference/generated/scipy.stats.median_abs_deviation.html) · [Pinned implementation](https://github.com/scipy/scipy/blob/79534f609a31941fc6076542cf0916400f4ac44d/scipy/stats/_stats_py.py#L3321-L3343) · [Reproducer](reproduce.py) · [Release output](evidence/repro-release.txt) · [Development output](evidence/repro-head.txt)

## Independent review

The draft locates the two central integer observations and represents their midpoint as an integer plus an optional half. It computes offsets using halved signed coordinates and restores the low bits, so opposite ends of the integer range can be subtracted without overflow. Masked slices select their middle observations from the valid count. User-supplied center functions continue to receive the original coordinates. [Patch and regression tests](fix.patch) · [Patched example output](evidence/repro-patched.txt)

Four new tests failed on the clean SciPy development implementation and passed after applying the patch. The full `test_stats.py` module had **1,370 passes, 24 skips and 3 expected failures**. All 23 MAD checks selected from the axis and missing-value suite also passed. Independent checks included exact rational references, full-range signed and unsigned integers, byte order, masked values and CPU backends. Of 680 additional NumPy samples, 679 produced the correctly rounded answer and one differed by one unit in the last place. The review includes separate tests on JAX, PyTorch, strict Array API and masked arrays. [Independent reference](evidence/verify.py) · [Full-range comparison](evidence/range-patched.txt) · [Backend output](evidence/backends-patched.txt) · [Independent patch review](evidence/patch-review.md) · [Suite output](evidence/test-patched.txt) · [Commands](evidence/commands.md)

The exact integer calculations add work on large arrays. In one Linux CPU benchmark, the 65,536-element high-origin sample took about 1.33 ms before and 1.98 ms after applying the draft. The development environment used the Python sources at `79534f6` and native extensions built at `6f9fede`. The five intervening file changes were all Python. All 797 installed upstream-tracked Python files matched the checked development revision before applying the patch. [Benchmark script](evidence/benchmark.py) · [Baseline timing](evidence/benchmark-head.txt) · [Patched timing](evidence/benchmark-patched.txt) · [Build and patch verification](evidence/source-check.txt)

## Upstream status

On December 5, 2026 UTC, the latest PyPI release and the current SciPy development branch both exhibited the error. The search found no earlier SciPy report or applicable SciPy fix for finite integer timestamps. **The numerical failure has direct prior art in other libraries.** In October, jmh530’s mir-stat patch addressed the same loss of unit spread near `2**60`. In November, Mateeh Ullah reported the failure for three consecutive integers in boltons, where a proposed fix was open at review time. The same small example also reproduced in statsmodels 0.15.0. [mir-stat fix](https://github.com/libmir/mir-stat/pull/203) · [boltons report](https://github.com/mahmoud/boltons/issues/769) · [boltons proposal](https://github.com/mahmoud/boltons/pull/781) · [Prior-art review and history](evidence/prior-art.md) · [Comparison output](evidence/comparisons.txt) · [Dated search results](evidence/searches.json) · [Registry issue #92](https://github.com/1337isnot1337/scientific-correctness/issues/92)
