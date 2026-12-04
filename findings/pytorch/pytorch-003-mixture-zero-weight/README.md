# PyTorch mixture moments include undefined zero-weight components

Verified on PyTorch main `61c6a1bc733c81fba35b1629a9279aa8d1b003b1` on
2026-12-04 UTC. The CPU runtime was nightly `2.17.0.dev20261203+cpu`
(`05929eeea0cdee9514cacf43f59c3356fcbc0ef5`). The wheel copies of the
distribution modules involved in the reproduction matched main byte for
byte. Regression tests ran from the pinned checkout.
[Pinned implementation](https://github.com/pytorch/pytorch/blob/61c6a1bc733c81fba35b1629a9279aa8d1b003b1/torch/distributions/mixture_same_family.py#L141-L158)

## Reproduction

Run in this finding’s directory with the recorded unpatched package installed.

```sh
python reproduce.py
```

Two mixtures each put all probability on the same Student's t law with
eight degrees of freedom, location 3, and unit scale. The zero-weight
component has 0.5 degrees of freedom in the first mixture and 1.5 in the
second. The definition of a mixture makes both laws identical to the
selected component. Its mean is 3 and its variance is `8/(8 - 2) = 4/3`,
which `scipy.stats.t.stats` confirms. The variance is independent of both
locations in each row, so its location gradient is zero.
[SciPy Student's t distribution](https://docs.scipy.org/doc/scipy/reference/generated/scipy.stats.t.html) · [Baseline output](evidence/baseline-output.txt) · [Patched output](evidence/patched-output.txt)

| Output | Current main | Reference and patched |
| --- | --- | --- |
| Means | `[nan, 3]` | `[3, 3]` |
| Variances | `[nan, nan]` | `[4/3, 4/3]` |
| Variance gradient with respect to locations | `[[0, nan], [0, 0]]` | `[[0, 0], [0, 0]]` |

## Cause and patch

The moment reductions multiply component moments by their weights. IEEE
arithmetic makes both `0 * NaN` and `0 * inf` evaluate to `NaN`, so an
unselectable component can contaminate the result. The patch masks nonfinite
values at exactly zero weight before each weighted reduction. It also masks
nonfinite deviations before squaring to prevent contamination during
backpropagation. Finite moments retain the original weight dependence at
zero. A positive-weight component still propagates undefined moments and
infinite variance where appropriate.

Both new cases failed on pristine main. The patched test file on CPU finished
with 246 passes, two skips, and two passing subtests. A separate batched
Gaussian control gave bitwise-equal moments and weight gradients before and
after the patch. Positive-weight Student's t controls retained undefined
moments or infinite variance as expected.
[Patch](fix.patch) · [Baseline failures](evidence/baseline-tests.txt) · [Targeted tests](evidence/targeted-tests.txt) · [Full distribution test file](evidence/distributions-tests.txt) · [Controls](evidence/controls.txt)

## Upstream status

The original PyTorch implementation PR #22742 introduced the moment
reductions. Open issue #207514 concerns batch shape and sampling. NumPyro
PR #2250 covers a related zero-weight problem in gradients of `log_prob`.
No matching moments report or fix surfaced in the queried GitHub issues,
PRs, relevant discussions, public release notes, or web results. The
report and patch remain local.
[PyTorch PR #22742](https://github.com/pytorch/pytorch/pull/22742) · [PyTorch issue #207514](https://github.com/pytorch/pytorch/issues/207514) · [NumPyro PR #2250](https://github.com/pyro-ppl/numpyro/pull/2250) · [Search results](evidence/prior-art.txt)

[Review PYTORCH-003](https://github.com/1337isnot1337/scientific-correctness/issues?q=is%3Aissue+PYTORCH-003+in%3Atitle) · [Default-branch comparison](../../../prior-art/default-branches.md#pytorch-003)
