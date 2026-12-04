# NumPy covariance changes when analytical weights are rescaled

The compiled NumPy development build from main at
`f14ff1a5b61f361633abe7e708e28dd055837b70` returns a sample
variance of 1 for `[1.0, 3.0]` with analytical weights
`[1e-200, 1e-200]`. Equal positive weights give the same result as
the unweighted sample variance, which is exactly 2. The runtime
version was `2.7.0.dev0+git20261204.f14ff1a` on CPython 3.14.
[Pinned source](https://github.com/numpy/numpy/blob/f14ff1a5b61f361633abe7e708e28dd055837b70/numpy/lib/_function_base_impl.py#L2876-L2938) · [Main verification](evidence/current-main.tsv)

## Reproduce

```python
from statistics import variance

import numpy as np

data = [1.0, 3.0]
print(variance(data))
for scale in (1.0, 1e-200, 1e200):
    print(np.cov(data, aweights=[scale, scale]).item())
```

For two observations with equal analytical weights, the weighted
center is 2. The sum of squared deviations is 2, and the sample
divisor is (2-1=1). A frequency of 2 for the first observation
gives the mean and sample variance of `[1, 1, 3]`, whose variance
is exactly `4/3`. The reproducer uses Python's
`statistics.variance` on these literal repeated observations.
[NumPy covariance formula and weight definitions](https://numpy.org/devdocs/reference/generated/numpy.cov.html)

| Analytical weights | Frequency weights | Unpatched main | Reference and patched |
| --- | --- | ---: | ---: |
| `[1, 1]` | Default | 2 | 2 |
| `[1e-200, 1e-200]` | Default | 1 | 2 |
| `[1e200, 1e200]` | Default | Infinity | 2 |
| `[1e308, 1e308]` | Default | NaN | 2 |
| `[1e-200, 1e-200]` | `[2, 1]` | 0.8888888888888887 | 4/3 |
| `[1e308, 1e-200, 1e-200]` | `[0, 2, 1]`¹ | 0.8888888888888887 | 4/3 |

¹ The observations in this row are `[0, 1, 3]`.
[Reproducer](reproduce.py) · [Unpatched output](evidence/before.txt) · [Patched output](evidence/after.txt)

## Root cause and patch

The degrees-of-freedom correction uses `sum(w * aweights)` before
dividing by the total combined weight. When each analytical weight
is `1e-200`, that intermediate rounds to zero, removing the
sample correction and silently returning the population variance.
Large values overflow when squared, and larger values can also
overflow the combined weight total.

The draft rescales finite analytical weights by a common power of
two before combining or squaring them. This multiplies the
covariance numerator and denominator by the same factor.
The scale comes from observations with nonzero frequency, so
an unused large weight cannot erase active small weights.
Frequency counts still represent literal repetitions, and their
array is left unmodified when forming the combined weights.
[Patch](fix.patch)

## Prior art and verification

The original weights PR #3864 and NumPy issue #23527 cover the
feature and a separate input error. I found no NumPy issue, PR,
Discussion, commit, or release note reporting or addressing this
analytical-weight failure in the sources searched. PyTorch issue
#203504 documents a related failure when the *weight sum* overflows
in `torch.cov` at zero correction. Its report covers PyTorch's
implementation and gives a separate reproduction.
[Original NumPy PR](https://github.com/numpy/numpy/pull/3864) · [NumPy issue #23527](https://github.com/numpy/numpy/issues/23527) · [Related PyTorch report](https://github.com/pytorch/pytorch/issues/203504) · [Search log](evidence/prior-art.txt)

Eight regressions fail before the patch and pass after it.
They cover extreme weights, repeated observations, an unused large
weight, and the population-variance case. NumPy's `lib` suite
had 5,077 baseline passes and 5,085 patched passes. Both runs
reported 193 skips, three expected failures, and one unexpected
pass. The patch applies to the verified main commit.
[Regression failures](evidence/regression-before.txt) · [Baseline suite](evidence/lib-baseline.txt) · [Patched suite](evidence/lib-tests.txt)

The draft is local and has received no human review.

[Review NUMPY-002](https://github.com/1337isnot1337/scientific-correctness/issues?q=is%3Aissue+NUMPY-002+in%3Atitle) · [Default-branch comparison](../../../prior-art/default-branches.md#numpy-002)
