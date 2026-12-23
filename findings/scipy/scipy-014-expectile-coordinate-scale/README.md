# SciPy expectiles can return an endpoint or NaN for two finite observations

On SciPy main, the 50% expectile of the float32 observations 1,000,000,000 and 1,000,000,256 is 1,000,000,256. The 50% expectile is the arithmetic mean, and the midpoint 1,000,000,128 is exactly representable as float32. Subtracting one billion from both observations gives the correct midpoint of 128. Tested December 4, 2026 on SciPy `2.0.0.dev0+git20261204.9ab5b97`, Python 3.14.10, NumPy `2.7.0.dev0+git20261204.f14ff1a` and PyTorch `2.15.0+cpu`. [Tested revision](https://github.com/scipy/scipy/commit/9ab5b97f7ac7fa68a509d511010999a590abf2ef) · [SciPy definition](https://docs.scipy.org/doc/scipy/reference/generated/scipy.stats.expectile.html)

## Reproduce

```python
import numpy as np
from scipy.stats import expectile

x = np.array([1_000_000_000, 1_000_000_256], dtype=np.float32)
print(float(expectile(x, 0.5)))         # 1000000256.0
print(float(expectile(x - x[0], 0.5)))  # 128.0
```

For two equally weighted observations `L < H`, the defining equation is `α(H − t) = (1 − α)(t − L)`. Solving gives `t = (1 − α)L + αH`. With positive weights, multiply each side of the equation by the weight of its observation. The reproducer evaluates that equation with Python fractions using the exact binary input values. All nine expected answers below are exactly representable.

| Inputs | SciPy main at α = ¼, ½, ¾ | Exact answers and results with the draft patch |
| --- | --- | --- |
| float32, [1,000,000,000, 1,000,000,256] | 1,000,000,000 · 1,000,000,256 · 1,000,000,256 | 1,000,000,064 · 1,000,000,128 · 1,000,000,192 |
| float64, [0, 2⁻¹⁰²⁰] | 0 · 2⁻¹⁰²⁰ · 2⁻¹⁰²⁰ | 2⁻¹⁰²² · 2⁻¹⁰²¹ · 3 × 2⁻¹⁰²² |
| float64, [−2¹⁰²³, 2¹⁰²³] | NaN · NaN · NaN | −2¹⁰²² · 0 · 2¹⁰²² |

The first two rows produced no warnings. The third produced overflow and invalid-multiply warnings. Even the smallest positive answer in the second row is a normal float64. [Reproducer](reproduce.py) · [Original output](evidence/baseline-output.txt) · [Patched output](evidence/patched-output.txt)

## Cause and draft fix

SciPy passes the sample extrema directly to its root finder. The stopping tests use both a relative tolerance on the coordinate and absolute tolerances on the bracket and residual. At a large common offset, the interval can satisfy the relative test at an endpoint. At tiny scales, the absolute tolerances can accept an endpoint. At opposite large extrema, the solver and balance equation can overflow when subtracting finite coordinates. [Expectile implementation](https://github.com/scipy/scipy/blob/9ab5b97f7ac7fa68a509d511010999a590abf2ef/scipy/stats/_stats_py.py#L10615-L10633) · [Default tolerances](https://github.com/scipy/scipy/blob/9ab5b97f7ac7fa68a509d511010999a590abf2ef/scipy/optimize/_chandrupatla.py#L144-L149) · [Stopping tests](https://github.com/scipy/scipy/blob/9ab5b97f7ac7fa68a509d511010999a590abf2ef/scipy/optimize/_chandrupatla.py#L186-L213)

The patch centers one-sided finite samples at the observation closest to zero, scales very small intervals up and very large intervals down, solves the same equation, and converts the answer back to the input units. An endpoint solution returns the original endpoint. The change is confined to the statistic and its tests. [Draft patch and regression test](fix.patch)

All 18 new assertions failed before the patch and passed afterward across NumPy and PyTorch CPU. The focused expectile and axis/NaN suites then had 77 passes and 27 skips. A separate NumPy check compared 952 weighted four-observation results against exact rational solutions, including repeated observations, subnormal inputs and nonzero common offsets. The accepted error was one output ULP plus the smallest subnormal plus eight times machine epsilon times the sample width. NaN handling and integer-weight replication checks also passed. [Baseline tests](evidence/baseline-tests.txt) · [Patched tests](evidence/patched-tests.txt) · [Reference checker](verify-controls.py) · [Reference output](evidence/controls.txt) · [Replay instructions](evidence/commands.md)

## Upstream status

The December 4 search covered open and closed issues and PRs, indexed comments, seven related discussions including inline reviews, commit history, and release notes. It found no direct upstream report or fix for these origin- and scale-dependent answers. Christian Lorentzen's original implementation PR discussed tolerances for distribution-property tests. Matt Haberland's vectorization PR introduced the current root solver. The separate registry case about observations with zero weight concerns the endpoint levels α = 0 and 1. An independent review on December 23, 2026 confirmed the present case. [Review record](../../../archive/review-2026-12-23/README.md) [Search record](evidence/prior-art.json) · [Original implementation](https://github.com/scipy/scipy/pull/17039) · [Earlier tolerance discussion](https://github.com/scipy/scipy/pull/17039#discussion_r978891958) · [Vectorization PR](https://github.com/scipy/scipy/pull/24181) · [SciPy 1.18 release notes](https://github.com/scipy/scipy/blob/9ab5b97f7ac7fa68a509d511010999a590abf2ef/doc/source/release/1.18.0-notes.rst) · [Zero-weight record](../scipy-007-expectile-zero-weight-endpoints/README.md) · [Registry review #62](https://github.com/1337isnot1337/scientific-correctness/issues/62)
