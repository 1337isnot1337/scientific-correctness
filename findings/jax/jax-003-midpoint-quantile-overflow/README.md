# JAX medians and midpoint quantiles can overflow on finite data

`jax.numpy.median` and `jax.numpy.quantile(..., method="midpoint")` can return infinity even when both selected values and their midpoint are representable. The same calculation is used by `nanmedian` and `nanquantile` with the midpoint method.

## Reproduction and reference

Run [reproduce.py](reproduce.py) with the current JAX development source and its compatible CPU runtime. It computes the exact midpoint of the two stored values using rational arithmetic, then rounds the result once to the input dtype. [Pinned quantile implementation](https://github.com/jax-ml/jax/blob/81ec5385caea16fa750cce3c3241ca3f8d6d2ee1/jax/_src/numpy/reductions.py#L2722)

| Input | Actual median and midpoint quantile | Expected |
| --- | ---: | ---: |
| Float16 `[40000, 60000]` | `inf` | `49984.0` |
| Float32 `[2e38, 3e38]` | `inf` | `2.500000072189495e+38` |

## Root cause and patch

Adding the two values before halving can overflow in the input dtype. Halving the values separately gives a finite sum, but the CPU compiler factors the common scale back out without a barrier. The patch retains the direct midpoint when finite and uses separately scaled operands with an optimization barrier otherwise. The regression covers positive and negative overflow and a pair of opposite signs across all four APIs. [Patch](fix.patch)

## Current development validation

Reproduced on JAX `0.12.2.dev20261204+81ec538` with CPU jaxlib `0.12.1`. All eight regression cases failed before the patch, and all 61 selected median, quantile, and percentile tests passed afterward with 64-bit mode enabled. A compiled batch of 30,000 seeded float16 pairs matched the correctly rounded float64 reference. The gradient of the patched median at the overflowing float32 pair was `[0.5, 0.5]`. The compiler check also records the eager and compiled results of the rejected implementation. [Pinned development revision](https://github.com/jax-ml/jax/commit/81ec5385caea16fa750cce3c3241ca3f8d6d2ee1) · [Current development output](evidence/development.txt) · [Patched output](evidence/patched.txt) · [Before tests](evidence/before-tests.txt) · [After tests](evidence/after-tests.txt) · [Compiler check](evidence/compiler-check.txt)

## Prior reports and attempted fixes

PR #2610 introduced the midpoint interpolation method. Issue #8513 concerns rounding in linear interpolation, issue #29572 concerns ties in the nearest method, and the changelog records a separate fix for zero-weight endpoints in weighted quantiles. Searches of public issue and pull request titles, bodies, and comments for midpoint or median overflow, low-precision input, and infinite midpoint results found no matching report or fix. [Implementation PR #2610](https://github.com/jax-ml/jax/pull/2610) · [Linear-interpolation issue #8513](https://github.com/jax-ml/jax/issues/8513) · [Nearest-method issue #29572](https://github.com/jax-ml/jax/issues/29572) · [Weighted endpoint PR #42190](https://github.com/jax-ml/jax/pull/42190)

## Update, December 23, 2026

Vineeth-Varanasi opened JAX PR #43662 for the same overflow on December 19. It is still open. With its change applied to the December 23 nightly, this record's reproducer prints the expected values. [Upstream PR](https://github.com/jax-ml/jax/pull/43662) · [Review record](../../../archive/review-2026-12-23/README.md#upstream-reports-since-december-3)

[Review JAX-003](https://github.com/1337isnot1337/scientific-correctness/issues/7) · [Default-branch comparison](../../../prior-art/default-branches.md#jax-003)
