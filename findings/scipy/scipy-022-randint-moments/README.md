# SCIPY-022 · A uniform draw from 16 integers can have negative reported variance

For a uniform draw from 100 through 115, SciPy reports a mean of −20.5 and a negative variance when both endpoints are eight-bit integers. The same variance error occurs with ordinary Python integers for a draw from the full unsigned 32-bit range.

```python
import numpy as np
from scipy.stats import randint

print(randint.stats(np.int8(100), np.int8(116), moments="mv"))
print(randint.var(0, 2**32))
```

| Distribution or control | SciPy 1.18.1 and development | Reference |
| --- | ---: | ---: |
| Mean over 100 through 115, `int8` endpoints | −20.5 | 107.5 |
| Variance over the same 16 values | −0.08333333333333333 | 21.25 |
| Excess kurtosis over those values | 1.2 | −1.2094117647058824 |
| Variance over 0 through `2**32 - 1` | −0.08333333333333333 | (2⁶⁴ − 1)/12 ≈ 1.5372286728091292e18 |
| Mean for `low=int64(-2**63)`, `high=uint64(2**63+3)` | −0.5 | 1 |
| Variance of five consecutive integers beginning at `10**18` | 2 | 2 |

The upper endpoint is exclusive. For endpoints `a, b` and width `d = b-a`, summing the equally weighted values gives mean `(a+b-1)/2` and variance `(d²-1)/12`. The example computes these with Python integers and exact fractions. The supplementary check also enumerates central moments directly on 112 small supports. Testing used the PyPI 1.18.1 wheel and a native build of development commit `6f9fede65849`, the default-branch tip on December 5, 2026 UTC. [SciPy distribution definition](https://docs.scipy.org/doc/scipy/reference/generated/scipy.stats.randint.html) · [Standalone example](reproduce.py) · [Release output](evidence/repro-release.txt) · [Development output](evidence/repro-head.txt) · [Environment and source](evidence/source-check.txt)

## Cause and proposed change

The endpoint sum and squared width are computed before conversion to floating point. In eight-bit arithmetic, 100 + 116 wraps to −40 and 16² wraps to zero. With signed 64-bit arithmetic, squaring the width 2³² also wraps to zero. Promoting both endpoints to binary64 at the start introduces a different error. It makes the endpoints of the five-value control above indistinguishable. [Pinned implementation](https://github.com/scipy/scipy/blob/6f9fede65849b39db0dc2526a640e44b2fa08e2c/scipy/stats/_discrete_distns.py#L1272-L1282)

The draft treats a 64-bit integer endpoint as two 32-bit pieces, forms sums and differences of the pieces, and evaluates the variance in floating point. This preserves narrow intervals around large integers and small means across large endpoints of opposite signs. For the full unsigned 32-bit example, the draft result is one binary64 spacing above the correctly rounded reference. [Draft patch and regression tests](fix.patch) · [Patched example output](evidence/repro-patched.txt)

Seven of eight new test cases failed on the development baseline. All eight passed after the draft, and both discrete-distribution test modules passed (506 cases). All 217 supplementary comparisons matched within their stated tolerances, including independently enumerated supports, seeded samples from eight integer dtypes and frozen-distribution controls. [Commands](evidence/commands.md) · [Baseline failures](evidence/test-head.txt) · [Patched tests](evidence/test-patched.txt) · [Supplementary checks](check_reference.py) · [Baseline comparisons](evidence/reference-head.txt) · [Patched comparisons](evidence/reference-patched.txt)

**Scope.** This draft covers inputs that reach the moment calculation. A separate endpoint comparison can reject a valid mixed integer/float interval before that calculation. For example, `randint.var(np.int64(2**55-1), np.float64(2**55))` returns NaN on the baseline and with the draft, although the interval contains a single value and has variance zero. The ordinary singleton conventions in SciPy are preserved by this draft.

## Upstream history

GitHub user arnaud-ma previously reported integer overflow in the probability mass function, and mdhaber widened the arithmetic in that method. SciPy’s 1.15.0 release notes list both. The moment implementation follows a separate path and reproduces on 1.18.1 and the current development tip. Searches of issues, pull requests, commits and release notes found no exact report of these moment examples. Checked December 5, 2026 UTC. [Issue #19759](https://github.com/scipy/scipy/issues/19759) · [PR #21353](https://github.com/scipy/scipy/pull/21353) · [Release notes](https://github.com/scipy/scipy/blob/6f9fede65849b39db0dc2526a640e44b2fa08e2c/doc/source/release/1.15.0-notes.rst) · [Search log](evidence/upstream-check.txt) · [Registry review #86](https://github.com/1337isnot1337/scientific-correctness/issues/86)

## Independent review

Three separate AI agents using the same model reviewed scientific validity, patch behavior and prior art on December 5, 2026 UTC. A second agent derived the 32-bit variance as the sum of the variances of 32 independent fair bits. It also used Python's standard library to compute population moments for the 16-value case. Four of thirteen quantities disagreed on the release and on development. All thirteen matched within tolerance with the patch. [Independent calculation](evidence/independent_reference.py) · [Release](evidence/independent-release.txt) · [Development](evidence/independent-head.txt) · [Patched](evidence/independent-patched.txt)

A separate patch reviewer verified 1,529 accepted integer intervals across all 64 ordered pairs of signed and unsigned integer dtypes. Every mean matched the correctly rounded reference, and every variance and excess kurtosis was within one unit in the last place. [Patch review](evidence/uniform-review.md) · [Review code](evidence/uniform-review.py) · [Observed output](evidence/uniform-own.txt) · [Independent prior-art review](evidence/independent-prior-art.md)
