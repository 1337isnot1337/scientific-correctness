# JAX Poisson CDF crosses an integer boundary early

JAX main at `a7f09b89d4ca64c0b9a57836cde43e6294bead35`
returns `0.735758900642395` for the Poisson CDF with mean 1
at the float32 immediately below 1. The mathematical result is
`exp(-1)`, approximately `0.36787944117144233`.
The run used JAX `0.12.2.dev20261203+a7f09b8` with CPU jaxlib
`0.12.1` and NumPy 2.5.5.
[Pinned source](https://github.com/jax-ml/jax/blob/a7f09b89d4ca64c0b9a57836cde43e6294bead35/jax/_src/scipy/stats/poisson.py#L89-L120) · [Main verification](evidence/current-main.tsv)

## Reproduce

```python
import math

import numpy as np
from jax.scipy.stats import poisson

one = np.float32(1)
k = np.nextafter(one, np.float32(0))
print(poisson.cdf(k, one))
print(math.exp(-1))
```

The event `X <= k` for `0 <= k < 1` contains only the outcome
`X=0`, with probability `exp(-1)`. At `k=1`, it contains
the outcomes 0 and 1, each with probability `exp(-1)`.
SciPy 1.18.1 agrees with this direct sum.
[JAX API](https://docs.jax.dev/en/latest/_autosummary/jax.scipy.stats.poisson.cdf.html)

| Float32 cutoff | Unpatched main | Exact reference | Patched |
| --- | ---: | ---: | ---: |
| `0.5` | 0.3678794503211975 | 0.36787944117144233 | 0.3678794503211975 |
| `0.99999994039535522` | 0.735758900642395 | 0.36787944117144233 | 0.3678794503211975 |
| `1` | 0.735758900642395 | 0.7357588823428847 | 0.735758900642395 |

[Reproducer](reproduce.py) · [Unpatched output](evidence/poisson-cdf-before.txt) · [Patched output](evidence/poisson-cdf-after.txt)

## Root cause and patch

The gamma-function identity requires shape `floor(k - loc) + 1`.
Main evaluates `floor(1 + (k - loc))` instead. Adding 1 to
the float32 predecessor of 1 rounds to 2, so the shape is
2 and the CDF erroneously includes the mass at 1.

The draft floors the shifted cutoff before adding 1. The
regression checks both sides of the CDF jump and compilation
with `jax.jit`. A separate CPU check also reproduced and
corrected the float64 case with X64 enabled. [Patch](fix.patch)

## Prior art and verification

The expression dates to the PR that introduced the Poisson CDF.
I found no matching report or fix in the JAX issues, PRs,
Discussions, commit messages, release notes, or the original
review. The reported case involves cutoffs adjacent to an integer
with mean 1, where the gamma routine gives the expected values
for both integer shape parameters.
[Original PR](https://github.com/jax-ml/jax/pull/5500) · [Blame record](evidence/poisson-cdf-blame.jsonl) · [Search log](evidence/poisson-cdf-prior-art.txt)

The new regression fails on main and passes with the draft.
All 48 Poisson tests pass on CPU. The patch applies cleanly
to the verified main commit.
[Unpatched regression](evidence/poisson-cdf-test-before.txt) · [Patched Poisson suite](evidence/poisson-tests.txt) · [Float64 check](evidence/poisson-cdf-float64.txt)

The draft is local and has received no human review.

[Review JAX-001](https://github.com/1337isnot1337/scientific-correctness/issues?q=is%3Aissue+JAX-001+in%3Atitle) · [Default-branch comparison](../../../prior-art/default-branches.md#jax-001)
