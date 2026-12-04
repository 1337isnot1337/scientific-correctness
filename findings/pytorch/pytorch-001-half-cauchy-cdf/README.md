# PyTorch half-Cauchy CDF drops small positive probabilities

Verified on PyTorch main `baa569be7876aa4196432e180a24a6d5edcde271` on
2026-12-04 UTC. The CPU runtime was nightly `2.17.0.dev20261203+cpu`
(`05929eeea0cdee9514cacf43f59c3356fcbc0ef5`). The wheel's distribution
modules used by the reproducer matched the pinned main source byte for byte.
The regression was added to and run from the pinned main checkout.
[Pinned implementation](https://github.com/pytorch/pytorch/blob/baa569be7876aa4196432e180a24a6d5edcde271/torch/distributions/half_cauchy.py#L83-L86)

## Reproduction

Run in this finding’s directory with the recorded unpatched package installed.

```sh
python reproduce.py
```

For scale 4 and a sample near `1e-20`, the CDF is positive and well within
the normal range of both dtypes. Direct integration of the half-Cauchy
density gives `F(x) = (2/π) atan(x/scale)` on its support. SciPy's
`halfcauchy.cdf` gives the same probabilities as the formula in this example.
Both current and patched code give 0 at `x = 0` and 0.5 at `x = 4`.
[SciPy formula](https://docs.scipy.org/doc/tutorial/stats/continuous_halfcauchy.html) · [Baseline output](evidence/baseline-output.txt) · [Patched output](evidence/patched-output.txt)

| Input dtype | Current main | Formula and SciPy | Patched |
| --- | ---: | ---: | ---: |
| float32 | 0 | `1.591549380411964e-21` | `1.591549317798423e-21` |
| float64 | 0 | `1.5915494309189533e-21` | `1.5915494309189533e-21` |

## Cause and patch

The existing formula calls the full Cauchy CDF and evaluates `2*F(x) - 1`.
The full Cauchy CDF rounds to 0.5 for these small positive inputs, losing the
offset that represents the half-Cauchy probability. The patch evaluates the
direct half-Cauchy formula in one line. The regression uses zero absolute
tolerance and also checks zero, the median, and the limit at infinity.
Both dtype cases failed before the change. The nine targeted CDF and
half-Cauchy tests passed after the change on CPU. The whole distribution
test file finished with 246 passes, two skips, and two passing subtests.
[Patch](fix.patch) · [Baseline test failures](evidence/baseline-tests.txt) · [Targeted tests](evidence/patched-tests.txt) · [Distribution tests](evidence/distributions-tests.txt)

## Upstream status

PyTorch #201397 and open PR #203700 address precision in the full Cauchy
lower tail, among other distributions. The proposed full Cauchy CDF still
rounds to 0.5 at the input in this report. Half-Cauchy would still apply
`2*0.5 - 1`. Closed PRs #193827 and #193692 proposed clamping outside-support
values and kept the subtractive expression. NumPyro #2328 fixed a related
half-Cauchy inverse-CDF endpoint and the full Cauchy lower tail.
[PyTorch #201397](https://github.com/pytorch/pytorch/issues/201397) · [PyTorch #203700](https://github.com/pytorch/pytorch/pull/203700/files) · [PyTorch #193827](https://github.com/pytorch/pytorch/pull/193827) · [PyTorch #193692](https://github.com/pytorch/pytorch/pull/193692) · [NumPyro #2328](https://github.com/pyro-ppl/numpyro/pull/2328)

No matching report or fix for the half-Cauchy CDF on its support surfaced in
the targeted issue and PR searches, linked discussions, or published release
notes. The report and patch are local drafts.
[Search results](evidence/prior-art.txt) · [PyTorch release notes](https://github.com/pytorch/pytorch/releases)

[Review PYTORCH-001](https://github.com/1337isnot1337/scientific-correctness/issues?q=is%3Aissue+PYTORCH-001+in%3Atitle) · [Default-branch comparison](../../../prior-art/default-branches.md#pytorch-001)
