# NUMPY-016 · NumPy can collapse distinct complex polynomial roots when inferring the domain

A monic polynomial with roots `A` and `A+4` has value `(2)(−2) = −4` at `A+2`. On Linux x86-64, both the roots and the midpoint are exactly representable in `np.clongdouble` for `A = 2**57`. NumPy infers a domain of width zero and returns NaN at the midpoint. Passing the two roots as the explicit domain gives exactly −4.

```python
import numpy as np
from numpy.polynomial import Polynomial, polyutils

A = np.longdouble(2)**57
roots = np.zeros(2, dtype=np.clongdouble)
roots.real = A, A + 4

print(np.diff(polyutils.getdomain(roots)))          # [0.+0.j], expected [4.+0.j]
print(Polynomial.fromroots(roots, domain=None)(A + 2))
print(Polynomial.fromroots(roots, domain=roots)(A + 2))
```

| Observation | NumPy 2.5.5 | Development `c8fa8d8` | Exact reference | Draft |
| --- | ---: | ---: | ---: | ---: |
| Inferred rectangle width for the two roots | 0 | 0 | 4 | 4 |
| Quadratic evaluated at its midpoint | NaN | NaN | −4 | −4 |
| Same quadratic with explicit domain | −4 | −4 | −4 | −4 |
| Eight-root example near 1, computed midpoint value divided by exact value | NaN | −9557.3333… | 1 | 1 |

The last row demonstrates a finite answer with the wrong sign. Let `h = 2**-62` and `B = 1 + 2**-52`. Place eight roots at `B + j*h` for `j = 0, 1, 2, 3, 5, 6, 7, 8`. At `B + 4*h` the four pairs of factors give the exact product `(4!)² h⁸`, approximately `2.81543e−147`. The exact explicit domain recovers this positive value on both versions. [Two-root example](reproduce.py) · [Independent eight-root calculation](evidence/independent_reference.py) · [Release results](evidence/independent-release.txt) · [Development results](evidence/independent-head.txt) · [Patched results](evidence/independent-patched.txt)

## Cause and applicability

For complex inputs, `getdomain` promises the lower-left and upper-right corners of the smallest enclosing axis-aligned rectangle. It computes the extrema at input precision, then constructs each corner using Python’s `complex(real, imag)`. That construction rounds both components to binary64. At `2**57`, the upward binary64 spacing is 32, so adding four gives the same rounded number. In development, the subsequent attempt to widen equal endpoints by one also rounds away. The utility can independently lose imaginary extent when the values differ by less than one binary64 spacing. [Rectangle contract and implementation](https://github.com/numpy/numpy/blob/c8fa8d8b9a58d4286e5d6d8865da6011c46d45cf/numpy/polynomial/polyutils.py#L194-L239) · [Polynomial product and domain handling](https://github.com/numpy/numpy/blob/c8fa8d8b9a58d4286e5d6d8865da6011c46d45cf/numpy/polynomial/_polybase.py#L1037-L1079)

These examples explicitly request `domain=None` to infer a domain. They depend on the platform’s actual long-double precision. The host had 63 fraction bits in `longdouble` and 52 in binary64. The standalone midpoint example requires at least 56; the eight-root example requires 62. The latest release and native default-branch build were checked on December 5, 2026 UTC. [Build and source verification](evidence/source-check.txt) · [Release reproduction](evidence/repro-release.txt) · [Development reproduction](evidence/repro-head.txt)

## Patch and independent review

The draft constructs the two corners in an array with at least complex128 precision and assigns the imaginary components directly. Extended-precision extrema retain their bits. Complex64 inputs continue to return complex128. The type declarations and their tests cover extended, ordinary and mixed complex inputs. [Patch and regressions](fix.patch) · [Patched reproduction](evidence/repro-patched.txt)

Three AI agents using the same model separately reviewed scientific validity, prior art and the patch. Two of four new runtime regression cases failed on the development baseline. All four passed with the patch, and the complete polynomial test suite passed all 632 cases. The patch reviewer checked 89 compatibility cases, all six polynomial bases, signed zeros, NaNs and extended-range inputs. The targeted typing test passed with NumPy’s pinned mypy 2.4.0. The review records limits of inference for an input annotated with unspecified complex precision. [Independent patch review](evidence/patch-review.md) · [Compatibility script](evidence/compatibility.py) · [Results](evidence/compatibility.txt) · [Test commands](evidence/commands.md) · [Failing regressions](evidence/test-head.txt) · [Patched suite](evidence/test-patched.txt)

## Upstream status

Charles Harris’s original polynomial implementation used this constructor in 2009. A November 2026 report by lesshaste covered equal endpoints for a single root. The subsequent fix by Prashik Humane widened degenerate domains. The failure here starts earlier, when two **distinct** coordinates round to the same corner. Searches of issues, PRs, source history, release notes and downstream projects found no earlier report or applicable fix for that narrowing. The earlier registry case NUMPY-006 concerns cancellation in an affine map with an explicit domain. [Single-root report](https://github.com/numpy/numpy/issues/33437) · [Merged fix](https://github.com/numpy/numpy/pull/33468) · [Earlier registry case](../numpy-006-polynomial-domain-translation/README.md) · [Independent prior-art review](evidence/prior-art.md) · [Search log](evidence/searches.txt) · [Registry review #88](https://github.com/1337isnot1337/scientific-correctness/issues/88)


The original singleton report also has a remaining large-coordinate case. On the tested development build, a single binary64 root `2**57` still yields NaN when the polynomial is evaluated at its next representable coordinate. The true value is 32. That singleton has zero width from the start and needs a change to the widening step. It is recorded with the prior report in the screening index. [Single-root replay](evidence/singleton.py) · [Outputs](evidence/singleton.txt) · [Screening record](../../../screening/README.md)
