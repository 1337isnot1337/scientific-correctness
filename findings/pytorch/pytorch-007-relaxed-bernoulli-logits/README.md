# PyTorch RelaxedBernoulli loses large logits in sampling and log-density

Two arithmetic paths disagree with the binary Concrete distribution for finite logits. The log-density can become `-inf` at an interior sample, and the reparameterized sampler can lose most of the location shift supplied by the caller.

## Reproduction and reference

Run [reproduce.py](reproduce.py) with the PyTorch environment described below. If `η` is the supplied logit, `τ` is the temperature, and `U` is uniform, then the logit of the sample is `(logit(U) + η) / τ`. Using the same random draw and changing `η` from zero to 100 at temperature 20 therefore adds exactly five. At `x = 0.5`, temperature one, and logit 1000, the logistic log-density and sigmoid Jacobian give `log(4) - 1000 - 2*log1p(exp(-1000))`. [Binary Concrete distribution, appendix B](https://arxiv.org/pdf/1611.00712#page=14) · [Pinned implementation](https://github.com/pytorch/pytorch/blob/75b7017820edada6f16fdc7d864a0843352cb47a/torch/distributions/relaxed_bernoulli.py#L105-L120)

| Result | Float32 actual | Float64 actual | Reference |
| --- | ---: | ---: | ---: |
| Log-density at `x = 0.5` | `-inf` | `-inf` | `-998.6137056388801` |
| Change in sampled log-odds | `0.7971196174621582` | `1.8021826694558576` | `5.0` |

## Root causes and patch

The density path takes an exponential before `log1p`, so a large positive argument overflows. The patch uses `logsigmoid` on each sign of the logistic argument. The sampler converts supplied logits to sigmoid probabilities and clamps them before converting them back to log-odds. It now retains the original logits, including through `expand`. When the caller supplies probabilities, the sampler computes their log-odds on each draw so that two successive backward passes use fresh autograd graphs. The regressions check the likelihood, sampled shifts, gradients, expansion, and repeated differentiation with respect to probabilities. [Patch](fix.patch)

## Current development validation

The PyTorch distribution source and its Python dependencies matched current `main` byte for byte. Tests used the CPU runtime `2.17.0.dev20261203+cpu` at `05929eeea0cdee9514cacf43f59c3356fcbc0ef5`, with the patched source loaded from the local checkout. Six regressions failed before the patch. The two repeated-gradient controls passed before and after. All eight focused cases passed after the patch, and the combined distribution suite passed 254 tests and two subtests with two skips. [Pinned development revision](https://github.com/pytorch/pytorch/commit/75b7017820edada6f16fdc7d864a0843352cb47a) · [Current development output](evidence/development.txt) · [Patched output](evidence/patched.txt) · [Before tests](evidence/before-tests.txt) · [After tests](evidence/after-tests.txt) · [Distribution suite](evidence/distribution-suite.txt)

## Prior reports and attempted fixes

PyTorch issue #18254 and Jittor PR #18484 concern numerical samples at the endpoints of the sigmoid transform. AiDotNet.Tensors PR #261 uses a stable softplus in its own RelaxedBernoulli implementation. Searches of PyTorch issue and pull request titles, bodies, and comments and public release notes found no report or patch for PyTorch's overflowing interior log-density or the loss of supplied log-odds during sampling. [PyTorch issue #18254](https://github.com/pytorch/pytorch/issues/18254) · [Jittor PR #18484](https://github.com/Jittor/jittor/pull/18484) · [AiDotNet.Tensors PR #261](https://github.com/ooples/AiDotNet.Tensors/pull/261/files)

[Review PYTORCH-007](https://github.com/1337isnot1337/scientific-correctness/issues?q=is%3Aissue+PYTORCH-007+in%3Atitle) · [Default-branch comparison](../../../prior-art/default-branches.md#pytorch-007)
