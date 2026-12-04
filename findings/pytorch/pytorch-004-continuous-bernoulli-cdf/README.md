# PyTorch continuous Bernoulli CDF loses small positive probabilities

Verified on PyTorch main `61c6a1bc733c81fba35b1629a9279aa8d1b003b1` on
2026-12-04 UTC. The CPU runtime was nightly `2.17.0.dev20261203+cpu`
(`05929eeea0cdee9514cacf43f59c3356fcbc0ef5`). The wheel's continuous Bernoulli
module matched main byte for byte. Regression tests ran from the pinned
checkout.
[Pinned implementation](https://github.com/pytorch/pytorch/blob/61c6a1bc733c81fba35b1629a9279aa8d1b003b1/torch/distributions/continuous_bernoulli.py#L192-L206)

## Reproduction

Run in this finding’s directory with the recorded unpatched package installed.

```sh
python reproduce.py
```

At `x = 1e-20`, the CDF returns signed or unsigned zero for these two
parameter values. The independent reference integrates the unnormalized
density from equation (6) of Loaiza-Ganem and Cunningham's paper over
`[0, x]` and `[0, 1]` with 70-digit `mpmath`, then takes the ratio. The CDF
at parameter 0.5 equals `x`, as expected for a uniform law.
[Paper, equation (6)](https://arxiv.org/pdf/1907.06845) · [Baseline output](evidence/baseline-output.txt) · [Patched output](evidence/patched-output.txt)

| Float64 parameter | Current main | Integrated reference | Patched |
| --- | ---: | ---: | ---: |
| `p = 0.25` | `-0` | `1.64791843300216445e-20` | `1.6479184330021643e-20` |
| `p = 0.75` | `0` | `5.49306144334054816e-21` | `5.4930614433405489e-21` |

## Cause and patch

The existing numerator evaluates `p**x * (1-p)**(1-x) + p - 1`. Close
to zero, the sum before subtracting 1 rounds to 1 and loses the offset
that determines the CDF. Set `L = log(p) - log1p(-p)`. The density is
proportional to `exp(L*x)`, so integrating and normalizing gives
`expm1(L*x) / expm1(L)`. The patch evaluates this expression with
PyTorch's existing cut probabilities and regime selection.

Both float32 and float64 regression cases failed on main. The patched
distribution test file on CPU finished with 246 passes, two skips, and
two passing subtests. A separate grid of 162 comparisons included clipped
extreme probabilities, the uniform case, and both support endpoints. The
maximum relative errors there were `5.21e-7` in float32 and `2.27e-15` in
float64. The patched CDF was monotone on this grid.
[Patch](fix.patch) · [Baseline failures](evidence/baseline-tests.txt) · [Targeted tests](evidence/targeted-tests.txt) · [Distribution tests](evidence/distributions-tests.txt) · [Grid controls](evidence/controls.txt)

All three local PyTorch patches applied together on the pinned main commit
and passed the distribution test file with 250 passes, two skips, and two
passing subtests. [Combined test run](evidence/combined-distributions-tests.txt)

## Upstream status

Original PR #34619 introduced the CDF expression. PR #141518 uses `expm1`
in the distribution's log normalizer. Issue #193690 concerns values outside
the support. A NumPyro fork proposal discusses cancellation in the uniform
limit and implements an inverse CDF. No matching report for positive inputs
near zero surfaced in repository or global issues and PRs, the linked
discussion, release notes, or web searches. The patch remains local.
[PyTorch PR #34619](https://github.com/pytorch/pytorch/pull/34619) · [PyTorch PR #141518](https://github.com/pytorch/pytorch/pull/141518) · [PyTorch issue #193690](https://github.com/pytorch/pytorch/issues/193690) · [NumPyro fork proposal](https://github.com/smellslikeml/numpyro/pull/2) · [Search results](evidence/prior-art.txt)

[Review PYTORCH-004](https://github.com/1337isnot1337/scientific-correctness/issues?q=is%3Aissue+PYTORCH-004+in%3Atitle) · [Default-branch comparison](../../../prior-art/default-branches.md#pytorch-004)
