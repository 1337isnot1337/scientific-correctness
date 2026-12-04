# PyTorch HalfNormal CDF rounds small positive probabilities to zero

`torch.distributions.HalfNormal.cdf` can return `0.0` for a strictly positive input with a readily representable probability.

## Reproduction and reference

Run [reproduce.py](reproduce.py) with the PyTorch environment described below. For scale `σ`, the probability that the absolute value of a normal draw is at most `x` is `erf(x/(σ√2))`. The reproduction evaluates that expression independently with `math.erf` at `x = 1e-20` and `σ = 2`. [Half-normal distribution definition](https://docs.scipy.org/doc/scipy/reference/generated/scipy.stats.halfnorm.html) · [Pinned PyTorch CDF](https://github.com/pytorch/pytorch/blob/75b7017820edada6f16fdc7d864a0843352cb47a/torch/distributions/half_normal.py#L75-L81)

| Dtype | Actual | Expected in the input dtype |
| --- | ---: | ---: |
| Float32 | `0.0` | `3.989422624096495e-21` |
| Float64 | `0.0` | `3.989422804014327e-21` |

## Root cause and patch

The implementation computes `2 * Normal.cdf(x) - 1`. Near zero, `Normal.cdf(x)` rounds to `0.5` before the subtraction. The patch evaluates the equivalent error function directly. The regression checks the probability with zero absolute tolerance so that zero cannot pass. [Patch](fix.patch)

## Current development validation

The HalfNormal and Normal source modules matched current `main` byte for byte. Tests used the CPU runtime `2.17.0.dev20261203+cpu` at `05929eeea0cdee9514cacf43f59c3356fcbc0ef5`, with the patched source loaded from the local checkout. The float32 and float64 regressions failed before the patch and passed afterward. The combined distribution suite passed 254 tests and two subtests with two skips. [Pinned development revision](https://github.com/pytorch/pytorch/commit/75b7017820edada6f16fdc7d864a0843352cb47a) · [Current development output](evidence/development.txt) · [Patched output](evidence/patched.txt) · [Before tests](evidence/before-tests.txt) · [After tests](evidence/after-tests.txt) · [Distribution suite](../pytorch-007-relaxed-bernoulli-logits/evidence/distribution-suite.txt)

## Prior reports and attempted fixes

Issue #46350 reported negative CDF values for negative observations. PR #50492 added support validation. Issue #207554 and open PR #207639 address rounding in the inverse CDF. The proposed inverse-CDF patch leaves the forward calculation in place. Searches of public issues, pull requests, release notes, and downstream discussions found no report or fix for the forward CDF losing a positive lower-tail probability on a valid input. [Negative-input issue #46350](https://github.com/pytorch/pytorch/issues/46350) · [Validation PR #50492](https://github.com/pytorch/pytorch/pull/50492) · [Inverse-CDF issue #207554](https://github.com/pytorch/pytorch/issues/207554) · [Inverse-CDF PR #207639](https://github.com/pytorch/pytorch/pull/207639/files)

[Review PYTORCH-005](https://github.com/1337isnot1337/scientific-correctness/issues?q=is%3Aissue+PYTORCH-005+in%3Atitle) · [Default-branch comparison](../../../prior-art/default-branches.md#pytorch-005)
