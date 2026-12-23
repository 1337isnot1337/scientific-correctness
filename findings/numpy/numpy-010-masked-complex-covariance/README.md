# NumPy masked covariance and correlation discard the imaginary part of observations

Multiplying a signal by `1j` rotates its phase and preserves its variance. On NumPy main (`2.7.0.dev0+git20261204.a595280`, December 4, 2026), `np.ma.cov(1j * np.arange(3))` gives zero instead of one. For the real signal and its rotated copy, NumPy’s masked functions also return an incorrect cross-covariance and an undefined correlation. This happens even when every observation is present. NumPy documents equivalence with its ordinary covariance and correlation routines on complete data. [Tested NumPy revision](https://github.com/numpy/numpy/commit/a595280102bbf157cd583a72df75d3ac9bfc7181) · [Masked covariance documentation](https://numpy.org/doc/stable/reference/generated/numpy.ma.cov.html) · [Masked correlation documentation](https://numpy.org/doc/stable/reference/generated/numpy.ma.corrcoef.html)

## Reproduce

```python
import numpy as np

u = np.arange(3)
z = np.array([u, 1j*u])
print(np.ma.cov(z))
print(np.ma.corrcoef(z))
```

| Quantity | NumPy main | Exact result | With draft patch |
| --- | ---: | ---: | ---: |
| Sample variance of `1j*u` | 0 | 1 | 1 |
| Sample covariance of `u` with `1j*u` | 0 | −i | −i |
| Correlation of `u` with `1j*u` | masked | −i | −i |

The centered first signal is (−1, 0, 1). The second is (−i, 0, i). Both have squared magnitudes summing to 2, so both sample variances are 2/(3−1) = 1. Multiplying the first signal by the conjugate of the second and summing gives −2i. Division by 2 gives the off-diagonal covariance −i. The two unit standard deviations give the same correlation. Ordinary `np.cov` agrees. The reproducer also adds a fourth observation whose value is masked in the second input. NumPy documents a common mask for the split inputs, so the expected matrix stays the same. [Reproducer](reproduce.py) · [Main output](evidence/baseline-output.txt) · [Patched output](evidence/patched-output.txt)

## Cause and draft fix

The shared input helper converts both variables to real `float` and emits `ComplexWarning`. By the time the covariance routine conjugates the second factor, its imaginary component is gone. The draft preserves complex inputs, promotes floating-point observations to at least double precision, and takes standard deviations from the real covariance diagonal. The eight regression cases cover rows, columns, both argument orders, and the two public functions. They check the output mask explicitly, since a masked entry can disappear from a numeric comparison. [Upstream casts](https://github.com/numpy/numpy/blob/a595280102bbf157cd583a72df75d3ac9bfc7181/numpy/ma/extras.py#L1671-L1702) · [Covariance calculation](https://github.com/numpy/numpy/blob/a595280102bbf157cd583a72df75d3ac9bfc7181/numpy/ma/extras.py#L1802-L1815) · [Draft patch with regression tests](fix.patch)

## Verification

All eight new regression cases failed against unmodified NumPy. Its test configuration promotes the complex-cast warning to an error. With the draft patch, the full masked-array suite recorded **4,451 passes and two pre-existing expected failures**. A separate calculation compared 972 matrix entries against scalar sums of centered complex products across complex64, complex128 and extended precision, with complete data and shared masks. Integer, real and numeric-string input controls also passed. The comparison used NumPy built from a clean development checkout on Linux x86-64 with CPython 3.14.10. [Baseline tests](evidence/baseline-tests.txt) · [Patched tests](evidence/patched-tests.txt) · [Independent reference](verify_controls.py) · [Reference output](evidence/reference-check.txt) · [Replay commands](evidence/commands.md)

## Upstream status

The December 4, 2026 search covered open and closed issues and PRs, issue comments, inline reviews on the related PRs, changes to the source file, and release notes. The real casts are visible in Pierre Gerard-Marchant’s original 2008 implementation. NumPy 2.1 changed how masked correlations are normalized. Its release notes say an array without missing values should give the same result as ordinary `corrcoef`. The closest historical precedent is the same error in top-level covariance. [Original implementation](https://github.com/numpy/numpy/commit/127d6ed3644fa236cefe1fbf5bffa38ed1993211) · [NumPy 2.1 release notes](https://github.com/numpy/numpy/blob/a595280102bbf157cd583a72df75d3ac9bfc7181/doc/source/release/2.1.0-notes.rst#L319-L333) · [Performance and normalization PR #26285](https://github.com/numpy/numpy/pull/26285) · [Search record](evidence/prior-art.json)

In 2012, Stephan Hoyer and Trac user mph independently reported that ordinary `np.cov` discarded imaginary input. The latter supplied the same three-observation phase example up to a translation. Joseph Martinot-Lagarde’s 2013 fix from PR #3882 changed `numpy/lib/function_base.py` and its tests. The separate masked implementation retained the cast. Searches found no report specifically identifying the surviving masked-array error. [Hoyer’s report #2680](https://github.com/numpy/numpy/issues/2680) · [mph’s example #597](https://github.com/numpy/numpy/issues/597) · [Earlier fix discussion](https://github.com/numpy/numpy/pull/3882) · [Applied fix for ordinary arrays](https://github.com/numpy/numpy/commit/84c52d80b05510e10e730ce9c8c026aadb429594)

Open PR #32525 addresses pairwise missing observations and single-variable correlation. I ran the complete `numpy/ma/extras.py` module from that PR’s head on the pinned development build. It still returned zero for the imaginary signal’s variance and a masked cross-correlation. The present regression is reproducible with two variables and no missing data. An independent review on December 23, 2026 confirmed it. [Review record](../../../archive/review-2026-12-23/README.md) [Upstream PR #32525](https://github.com/numpy/numpy/pull/32525) · [PR-head module](https://github.com/numpy/numpy/blob/0ee3479f356f4fd288b40166f87a07b613d67a92/numpy/ma/extras.py) · [PR-module output](evidence/related-pr-output.txt) · [Registry review #65](https://github.com/1337isnot1337/scientific-correctness/issues/65)
