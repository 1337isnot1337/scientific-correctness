# SciPy rounds positive Russell–Rao dissimilarities to zero

Two Boolean observations agree on 4,095 present features. On the remaining feature, one observation is true and the other is false. With an array of 4,096 unit weights stored as float16, `scipy.spatial.distance.russellrao` returns **0**. The exact dissimilarity is **1/4,096**, or **0.000244140625**, which float16 represents exactly.

```python
import numpy as np
from scipy.spatial.distance import russellrao

x = np.ones(4096, dtype=bool)
y = x.copy()
y[-1] = False
print(russellrao(x, y, w=np.ones(4096, dtype=np.float16)))
```

## Which calculations are affected?

The numerator is the total weight of the features for which at least one observation is false. The denominator is the total weight of all features. The CRAN package abdiv documents the equivalent unweighted numerator as the sum of the three counts for true/false, false/true and false/false. For two observations `[True, False]` and `[True, True]` with weights `[1, s]`, the dissimilarity is exactly `s / (1 + s)`. The examples below use positive weights and Boolean data throughout. [SciPy’s definition](https://docs.scipy.org/doc/scipy/reference/generated/scipy.spatial.distance.russellrao.html) · [abdiv’s independent formula](https://github.com/cran/abdiv/blob/8119de91a112e4e6460036a86b5f0f0a1ebd23d8/R/beta.R#L759-L767) · [Exact-fraction reproducer](reproduce.py)

| Weights | Exact result | Scalar result before patch | Named `pdist` and `cdist` metrics before patch |
| --- | --- | --- | --- |
| 4,096 float16 unit weights, one differing feature | 1/4,096 | 0 | 0.000244140625 |
| Two features with float32 weights 1 and 2⁻²⁵ | 1/33,554,433 | 0 | ≈ 2.98023215 × 10⁻⁸ |
| Two features with float64 weights 1 and 2⁻⁵⁴ | 1/18,014,398,509,481,985 | 0 | 0 |
| Two features with unit float64 weights | 1/2 | 0.5 | 0.5 |

Running the released R function from abdiv 0.2.0 gave exactly 0.000244140625 for the 4,096-feature unit-weight example. [R output](evidence/r-reference.txt)

The C++ pairwise routines use double precision with these inputs. They can distinguish the first two examples and exhibit the same loss on the third. [Baseline output](evidence/baseline-output.txt) · [Patched output](evidence/patched-output.txt)

## Cause and draft fix

Both implementations subtract the joint-true weight from the total weight. In the float16 example, the joint-true count of 4,095 rounds to 4,096, and subtracting from 4,096 gives zero. In the float64 example, adding 2⁻⁵⁴ to 1 rounds to 1. Summing the non-joint-true weights directly gives the numerator in both cases, including a feature where both observations are false. The draft uses this form in the scalar and batched Python function and in both C++ pairwise paths. [Python implementation](https://github.com/scipy/scipy/blob/5d9605d01d086dbaa1f41f48636f39adabca85af/scipy/spatial/distance/_distance.py#L1514-L1518) · [C++ implementation](https://github.com/scipy/scipy/blob/5d9605d01d086dbaa1f41f48636f39adabca85af/scipy/spatial/distance/src/distance_metrics.h#L534-L578) · [Draft patch and regression tests](fix.patch)

## Development-version validation

Tested on December 4, 2026 with a fresh native build of SciPy `2.0.0.dev0+git20261204.5d9605d`, the current default-branch commit. The run covered NumPy 2.5.5 and Array API Strict 2.6.1 on CPython 3.14.10. [Upstream revision](https://github.com/scipy/scipy/commit/5d9605d01d086dbaa1f41f48636f39adabca85af) · [Build details](evidence/builds.txt) · [Reproduction commands](evidence/commands.md)

Five of the six new checks failed on the baseline. The sixth, the float32 case on Array API Strict, already gave the correct result because that backend summed these weights in float64. All six passed after the patch. The existing distance module had 1,152 passes and nine skips on the baseline. With the new regressions and draft fix, the complete module had 1,158 passes and nine skips. [Baseline regressions](evidence/baseline-regressions.txt) · [Patched regressions](evidence/patched-regressions.txt) · [Baseline module](evidence/baseline-suite.txt) · [Patched module](evidence/patched-suite.txt)

An additional check enumerated all pairs of three-feature Boolean observations with five weight schemes. All 780 scalar-batch, condensed and cross-distance entries agreed with a rational reference within four machine epsilons of relative tolerance, with zero absolute tolerance. [Control script](verify-controls.py) · [Control output](evidence/controls.txt)

## Prior art and upstream status

SciPy issue #11512 concerns numerical inputs outside the Boolean domain. Issue #21135 and its open PR #21601 cover indeterminate distances for degenerate inputs, including all-zero weights. The proposed C++ patch still computes `n - ntt` for the numerator. Here the denominator is positive and every coordinate is Boolean. [Non-Boolean input report](https://github.com/scipy/scipy/issues/11512) · [Degenerate-input report](https://github.com/scipy/scipy/issues/21135) · [Proposed handling of degenerate inputs](https://github.com/scipy/scipy/pull/21601/files)

In 2017, apbard added weights to the Python function. That patch summed all weights and subtracted the joint-true total. The feature shipped with SciPy 1.0.0. [Original weighted implementation](https://github.com/scipy/scipy/pull/7630/files) · [1.0.0 release notes](https://github.com/scipy/scipy/blob/5d9605d01d086dbaa1f41f48636f39adabca85af/doc/source/release/1.0.0-notes.rst#L269)

The pairwise implementation entered through PR #17538, following earlier work in #14640 and #17522. The 1.11.0 release notes record that change. The 2026 changes for batching, Array API support, and real-valued outputs retained the subtraction. The December 4 search of open and closed issues, PRs, review comments, commit history, release notes and downstream reports found no earlier report or fix for this cancellation with positive weights. [C++ implementation history](https://github.com/scipy/scipy/pull/17538) · [Release notes](https://github.com/scipy/scipy/blob/5d9605d01d086dbaa1f41f48636f39adabca85af/doc/source/release/1.11.0-notes.rst#L709) · [Batching](https://github.com/scipy/scipy/pull/26421) · [Array API support](https://github.com/scipy/scipy/pull/26767) · [Real-valued output change](https://github.com/scipy/scipy/pull/26835) · [Dated search results](evidence/prior-art.json)

Independent scientific and patch review is open. [Registry issue #45](https://github.com/1337isnot1337/scientific-correctness/issues/45)
