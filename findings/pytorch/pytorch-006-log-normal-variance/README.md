# PyTorch log-normal variance can return NaN for a finite spread

`torch.distributions.LogNormal.variance` can multiply an overflowing factor by an underflowing factor, returning `NaN` where the variance is representable. Tiny positive scales can trigger the same error when squaring the scale rounds to zero.

## Reproduction and reference

Run [reproduce.py](reproduce.py) with the PyTorch environment described below. The independent reference evaluates `exp(2*loc + scale**2) * (exp(scale**2) - 1)` in Decimal arithmetic with 450 digits, starting from the floating-point parameters actually stored by PyTorch. [Distribution documentation](https://docs.pytorch.org/docs/stable/distributions#lognormal) · [Pinned implementation](https://github.com/pytorch/pytorch/blob/1aa1ac4522f00cffb0a530d3701457631bf53629/torch/distributions/log_normal.py#L68-L73)

| Dtype | Location | Scale | Actual | Reference |
| --- | ---: | ---: | ---: | ---: |
| Float32 | `-124` | `12` | `NaN` | `2.35385266837e17` |
| Float32 | `60` | `1e-24` | `NaN` | `13041.8092936` |
| Float64 | `-1000` | `32` | `NaN` | `7.01673591210e20` |
| Float64 | `400` | `1e-180` | `NaN` | `2.72637457211e-13` |

## Root cause and patch

The original expression separately evaluates `expm1(scale**2)` and `exp(2*loc + scale**2)`. The patch computes the log variance as `2*(loc + scale**2) + log(1 - exp(-scale**2))` before exponentiating once. It evaluates the correction with `expm1` and uses `2*log(scale)` when the squared scale is below the normal range. At that scale, the difference between the correction and `2*log(scale)` is below working precision. The regression checks both underflow and overflow alongside the analytic gradients with respect to location and scale. [Patch](fix.patch)

## Current development validation

The LogNormal module and its Python dependencies matched current `main` byte for byte. Tests used CPU runtime `2.17.0.dev20261203+cpu` at `05929eeea0cdee9514cacf43f59c3356fcbc0ef5` and loaded the patched module from the local checkout. Both dtype regressions failed before the patch. All five log-normal tests passed afterward. The combined distribution suite passed 256 tests and two subtests with two skips. An additional 190-case grid compared the patch with the Decimal reference across float16, float32, and float64. No result was `NaN`, and overflow classification agreed across the grid. [Development revision](https://github.com/pytorch/pytorch/commit/1aa1ac4522f00cffb0a530d3701457631bf53629) · [Source verification](evidence/source-verification.txt) · [Current development output](evidence/development.txt) · [Patched output](evidence/patched.txt) · [Before tests](evidence/before-tests.txt) · [After tests](evidence/after-tests.txt) · [Distribution suite](evidence/distribution-suite.txt) · [Grid comparison](evidence/controls.txt)

## Prior reports and attempted fixes

PyTorch issue #203520 tracks intermediate overflow and underflow generally. Its linked report #203245 covers Beta, Dirichlet, and Gamma variances and several other distribution methods. A public tutorial discusses unstable log-normal variance but still exponentiates the squared scale before taking its logarithm. The PyTorch issue and PR search, umbrella discussion, and public cross-project search found no exact reproducer or fix for the overflow and underflow cases above. [PyTorch umbrella issue #203520](https://github.com/pytorch/pytorch/issues/203520) · [Adjacent variance report #203245](https://github.com/pytorch/pytorch/issues/203245) · [Public log-normal variance discussion](https://runebook.dev/ja/docs/pytorch/distributions/torch.distributions.log_normal.LogNormal.variance)

[Review PYTORCH-006](https://github.com/1337isnot1337/scientific-correctness/issues?q=is%3Aissue+PYTORCH-006+in%3Atitle) · [Default-branch comparison](../../../prior-art/default-branches.md#pytorch-006)
