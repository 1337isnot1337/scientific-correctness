# NumPy drops exact coordinate shifts when evaluating a polynomial

A degree-one polynomial that should give `[1, 1.5, 2]` returns `[0, 0.5, 1]` after translating its coordinate window by one. Both endpoints, the intermediate coordinate, the offset and the correct results are exactly representable in float64. This reproduces on the December 4, 2026 NumPy development tip, `2.7.0.dev0+git20261204.a595280`. [Tested revision](https://github.com/numpy/numpy/commit/a595280102bbf157cd583a72df75d3ac9bfc7181) · [Registry review](https://github.com/1337isnot1337/scientific-correctness/issues/48)

```python
from numpy.polynomial import Polynomial

n = 1_000_000_000
p = Polynomial([-n, 1], domain=[n, n+1], window=[n+1, n+2])
print(p([n, n+0.5, n+1]))  # [0.  0.5 1. ]
```

NumPy defines the coordinate transformation by its endpoints. These endpoints give the translation `t = x + 1`. The coefficients specify `p(x) = -n + t`, so the correct answers follow directly. The public `p.mapparms()` returns an offset of 0 and a scale of 1. Its correct offset is 1. The same failure occurs with float32 endpoints at a substantially smaller coordinate. [NumPy's definition](https://numpy.org/doc/stable/reference/generated/numpy.polynomial.polynomial.Polynomial.mapparms.html) · [Independent rational reference](reproduce.py)

| Coordinate type | Left endpoint | Measured polynomial values | Exact values |
| --- | ---: | --- | --- |
| float64 | 1,000,000,000 | 0, 0.5, 1 | 1, 1.5, 2 |
| float32 | 16,384 | 0, 0.5, 1 | 1, 1.5, 2 |
| float64 control | 0 | 1, 1.5, 2 | 1, 1.5, 2 |

## Root cause and proposed fix

For a source domain `[a,b]` and window `[c,d]`, NumPy computes the offset as `(b*c - a*d)/(b-a)`. In the example, `(n+1)²` and `n(n+2)` differ by exactly one, yet round to the same float64 value before subtraction. Evaluating the polynomial uses this erroneous offset directly. [Offset calculation](https://github.com/numpy/numpy/blob/a595280102bbf157cd583a72df75d3ac9bfc7181/numpy/polynomial/polyutils.py#L282-L286) · [Polynomial evaluation](https://github.com/numpy/numpy/blob/a595280102bbf157cd583a72df75d3ac9bfc7181/numpy/polynomial/_polybase.py#L510-L512)

The draft uses Kahan's compensated difference of products when real floating-point products cancel. Fused multiply-add recovers the rounding error in one product and combines the other multiplication with the subtraction. The implementation handles an identical domain and window directly. The correction also works when the slope differs from one. Its scope is finite products in real float16, float32 or float64 arithmetic. Overflow in the endpoint products or widths is a separate numerical limitation. [Draft patch and regression tests](fix.patch) · [Numerical method](https://doi.org/10.1090/S0025-5718-2013-02679-8)

## Verification and review

All six new regression cases failed on the clean implementation. With the patch, all 634 tests in NumPy's polynomial suite passed. A separate script checked 648 exactly representable maps in both directions, including negative slopes. Among 4,000 further seeded maps, the patched offset was closer to the exact rational answer in 3,678 cases and tied the original error in 322. [Baseline predictions](evidence/baseline-output.txt) · [Patched predictions](evidence/patched-output.txt) · [Commands and full test results](evidence/commands.md) · [Control script](verify-controls.py) · [Control output](evidence/controls.txt)

On this host, the median scalar call on the translated window rose from 1.38 to 1.64 microseconds. The default domain and window fell from 1.49 to 1.25 microseconds. These timings use a single degree-one polynomial and five paired samples. [Timing samples](evidence/timings.txt) · [Timing script](verify-timing.py)

The prior-art search covered issue and PR titles, bodies and comments, commit history, release notes, and a cross-project search on December 4, 2026. The earlier domain/window discussion clarifies how to interpret the coefficients. Another report evaluates fitted coefficients without applying the coordinate transformation. A recent fix addresses a zero-width domain when constructing a polynomial from a single root. I found no earlier NumPy report of the rounded endpoint products erasing a translation in a nonzero-width domain. Independent review is open. [Domain and window discussion](https://github.com/numpy/numpy/issues/9533) · [Coefficient evaluation report](https://github.com/numpy/numpy/issues/22104) · [Single-root fix](https://github.com/numpy/numpy/pull/33468) · [Dated search results](evidence/prior-art.json)
