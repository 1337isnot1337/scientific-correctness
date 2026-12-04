# JAX Poisson entropy overflows for large finite means

Verified on JAX main `a7f09b89d4ca64c0b9a57836cde43e6294bead35`, version
`0.12.2.dev20261203+a7f09b8`, on 2026-12-04 UTC. The CPU run used
`jaxlib 0.12.1`, with JAX 64-bit mode enabled to exercise both input types.
Reverified after main moved to `a5479643912f35a4f2e99952597ecfdf64340a26`,
version `0.12.2.dev20261204+a547964`. Both checkouts produced the same results.
[Current verified source](https://github.com/jax-ml/jax/blob/a5479643912f35a4f2e99952597ecfdf64340a26/jax/_src/scipy/stats/poisson.py#L249) · [Refreshed baseline](evidence/refreshed-baseline-output.txt) · [Refreshed patched output](evidence/refreshed-patched-output.txt)

## Reproduction

Run in this finding’s directory with the recorded unpatched JAX frontend installed. The reproducer
uses one scalar mean for the entropy and another for its gradient. The
gradient reference is in the normal range of the input type.

```sh
python reproduce.py
```

| Result | Mean | Current main | Mathematical reference | Patched |
| --- | ---: | ---: | ---: | ---: |
| float32 entropy | `8.507058666e37` | `inf` | `45.0872108787` | `45.0872116089` |
| float32 entropy gradient | `1.063382333e37` | `0` | `4.701977684e-38` | `4.701977964e-38` |
| float64 entropy | `4.494232837e307` | `inf` | `355.6171477993` | `355.6171477993` |
| float64 entropy gradient | `5.617791046e306` | `0` | `8.900295434e-308` | `8.900295434e-308` |

Eager and JIT results agree in all four cases. For the entropy reference,
Theorem 2 with `m = 1` bounds the true Poisson entropy between
`L - 5/(6μ) - 1/(6μ²)` and `L + 1/(6μ)`, where
`L = (log(2π) + 1 + log(μ))/2`. The interval is far narrower than machine
precision at these means. The gradient reference differentiates JAX's stated
large-mean approximation. Its leading term is `0.5/μ`, and the omitted
correction `1/(12μ²)` is negligible at these means.
[Adell, Lekuona and Yu, Theorem 2](https://arxiv.org/abs/1001.2897) · [Baseline output](evidence/baseline-output.txt) · [Patched output](evidence/patched-output.txt)

## Cause and patch

`_entropy_large_mu` forms `2πeμ` before taking its logarithm. The product
overflows at the entropy inputs above. At the gradient inputs the product
fits, but its reciprocal is subnormal and the tested CPU path flushes it to
zero before rescaling. The entropy and its gradient both fit in their output
types at the respective inputs.

The patch adds `log(2πe)` and `log(μ)` and evaluates the correction as
`(1/12)/μ`. This keeps the approximation and avoids both oversized products.
The entropy and gradient regressions each failed for both types on pristine
main. All 57 Poisson tests passed with 64-bit mode enabled after the patch.
The default configuration passed 49 Poisson tests. Applying this patch and
the Poisson CDF patch together passed 58 Poisson tests in 64-bit mode.
Verification used CPU.
[Patch](fix.patch) · [Baseline test failures](evidence/baseline-tests.txt) · [Refreshed head tests](evidence/refreshed-patched-tests.txt) · [Default configuration](evidence/patched-default-tests.txt) · [Combined tests](evidence/combined-tests.txt)

## Upstream status

The earlier report #40969 and closed alternative #41016 identify NaN gradients
from underflow in the unselected small- and medium-mean summation branches.
Merged PR #41463 fixed that behavior and added tests through `μ = 1e6`.
The changelog records that correction. The selected large-mean expression
still contains the overflowing product on the pinned main commit.
[Issue #40969](https://github.com/jax-ml/jax/issues/40969) · [PR #41016](https://github.com/jax-ml/jax/pull/41016) · [PR #41463](https://github.com/jax-ml/jax/pull/41463) · [Changelog](https://github.com/jax-ml/jax/blob/a7f09b89d4ca64c0b9a57836cde43e6294bead35/CHANGELOG.md#L796-L800)

No public issue or PR matching the infinity or zero-gradient cases surfaced
in the repository and global issue searches, linked discussions, changelog,
or web searches. The JAX special-functions meta-issue discusses extreme inputs
generally. The patch and report are local drafts.
[Search results](evidence/prior-art.txt) · [JAX meta-issue #38651](https://github.com/jax-ml/jax/issues/38651)

[Review JAX-002](https://github.com/1337isnot1337/scientific-correctness/issues?q=is%3Aissue+JAX-002+in%3Atitle) · [Default-branch comparison](../../../prior-art/default-branches.md#jax-002)
