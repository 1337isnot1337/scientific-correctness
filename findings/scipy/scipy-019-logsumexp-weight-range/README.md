# SciPy logsumexp can return infinity or NaN for finite weighted sums in log space

`scipy.special.logsumexp([1001.0, 1000.0], b=[1e-250, 1e250], return_sign=True)` returns `(inf, +1)` on current SciPy main. Both weights are finite normal binary64 values. The documented formula gives a log magnitude of approximately `1575.64627324851` and sign `+1`. Negating the larger weight makes SciPy return `(NaN, NaN)`, while the reference keeps that log magnitude and gives sign `−1`. [SciPy logsumexp definition](https://docs.scipy.org/doc/scipy/reference/generated/scipy.special.logsumexp.html) · [Registry review](https://github.com/1337isnot1337/scientific-correctness/issues/79)

## Reproduction and numerical reference

Run `python reproduce.py` with the development build. The reproducer evaluates each weighted exponential and the signed sum with 90-digit decimal arithmetic using the exact binary64 inputs. It also tests a case with a subnormal smaller weight, a lower exponent offset, and ordinary weights. [Reproducer](reproduce.py) · [Baseline output](evidence/baseline.txt) · [Patched output](evidence/patched.txt)

## Cause and draft patch

The implementation shifts the exponents by their largest value and separates the contribution at that value, `m`, from the shifted sum of the remaining terms, `s`. Its accuracy adjustment evaluates `s / m` before computing `log1p`. The weight at the largest exponent can be so small that this quotient overflows, even when both `m` and `s` are representable. The fallback evaluates the original exponents directly, which overflows at an offset of 1,000.

The draft factors out the larger absolute contribution for weighted real inputs with a finite remainder and nonzero leading contribution. This bounds the magnitude of the quotient by one. It retains the signs of both terms and uses the existing `log1p` calculation. The reproducer also shows a limit of the draft. The shifted exponential can underflow before multiplication by its weight. In that case both versions return about `539.483` instead of the reference `825.646`. [Draft patch](fix.patch)

## Development verification

The tests used a native SciPy `2.0.0.dev0+git20261204.6f9fede` build of the upstream tip checked on 2026-12-04, with NumPy 2.5.5 under CPython 3.14.10 on Linux x86-64. The installed baseline implementation and tests matched the pinned source before adding the regression cases. All four new cases failed before the patch across float32 and float64 on NumPy and Array API Strict. With the new cases deselected, the baseline passed 805 tests. The patched suite passed 809 tests, including the four new cases. Both runs had two expected failures. [Upstream revision](https://github.com/scipy/scipy/commit/6f9fede65849b39db0dc2526a640e44b2fa08e2c) · [Build and test commands](evidence/commands.md) · [Baseline regressions](evidence/baseline-tests.txt) · [Baseline module tests](evidence/baseline-suite.txt) · [Patched module tests](evidence/patched-tests.txt)

## Prior reports and attempted fixes

On 2026-12-04 I searched SciPy issues, pull requests, comments, source history, and release notes for combinations of `logsumexp`, `weight`, `overflow`, and `cancellation`. PR #21597 introduced the `log1p` adjustment to preserve small corrections. The current source also mentions incorporating weight magnitudes into the shift. PR #22910 addressed sign handling with negative weights. Issue #26340 and PRs #26342 and #26468 identify a related failure when exactly cancelling leading weights make `m` zero. Their proposed changes check for that zero. Here there is a single leading term with a finite, nonzero weight. I found no earlier report of this overflow with a nonzero leading weight. [Precision improvement](https://github.com/scipy/scipy/pull/21597) · [Negative weight handling](https://github.com/scipy/scipy/pull/22910) · [Cancellation issue](https://github.com/scipy/scipy/issues/26340) · [Proposal #26342](https://github.com/scipy/scipy/pull/26342) · [Proposal #26468](https://github.com/scipy/scipy/pull/26468)
