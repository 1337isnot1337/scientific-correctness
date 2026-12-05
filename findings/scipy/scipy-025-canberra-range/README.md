# SCIPY-025 · Changing the units of a finite vector can reverse its nearest neighbor

The one-dimensional Canberra distance from 2 to 15/8 is exactly 1/31. From 2 to 3 it is 1/5. Multiplying every coordinate by the same positive number cancels between the numerator and denominator of each distance. In both SciPy 1.18.1 and development revision `79534f6`, choosing an exactly representable power of two changes the reported distance to the farther candidate to zero. [SciPy’s definition](https://docs.scipy.org/doc/scipy/reference/generated/scipy.spatial.distance.canberra.html)

```python
import numpy as np
from scipy.spatial.distance import cdist

for scale in (1., 2.**1022):
    query = np.array([[2.]]) * scale
    candidates = np.array([[15/8], [3.]]) * scale
    print(cdist(query, candidates, metric="canberra")[0])
# [0.03225806 0.2       ]
# [0.03225806 0.        ]
```

For vectors with real coordinates `u` and `v`, SciPy sums `abs(u-v)/(abs(u)+abs(v))` over the coordinates, with a zero contribution for two zeros. After rescaling 2 and 3 by `s = 2**1022`, the denominator `5*s` exceeds the binary64 range. The difference `s` and the final ratio 1/5 remain representable to ordinary binary64 precision. Opposite signs can overflow both intermediates. The compiled weighted kernel also multiplies by the weight before dividing, which can lose a finite result even when the unweighted ratio is easy to compute. [Python source](https://github.com/scipy/scipy/blob/79534f609a31941fc6076542cf0916400f4ac44d/scipy/spatial/distance/_distance.py#L1191-L1203) · [Native pairwise code](https://github.com/scipy/scipy/blob/79534f609a31941fc6076542cf0916400f4ac44d/scipy/spatial/distance/src/distance_metrics.h#L325-L346)

| Real coordinates and weight | Expected | Release scalar | Development scalar | Release and development named pairwise metric | Draft |
| --- | ---: | ---: | ---: | ---: | ---: |
| `3*s, 2*s`, weight 1 | 1/5 | 0 | 0 | 0 | 0.2 |
| `2*s, -2*s`, weight 1 | 1 | 0 | NaN | NaN | 1 |
| `3, 1`, weight `2**1023` | 2^1022 | 2^1022 | 2^1022 | infinity | 2^1022 |
| `2**-600, 0`, weight `2**-600` | 2^−600 | 2^−600 | 2^−600 | 0 | 2^−600 |

The release’s scalar implementation discarded the NaN coordinate from the opposite-sign example when summing; the current development implementation propagates it. [Reproducer](reproduce.py) · [Release output](evidence/independent-release.txt) · [Development output](evidence/independent-head.txt) · [Patched output](evidence/independent-patched.txt)

## Upstream status

Ruiqi Dong reported the same floating-point overflow in Apache Commons Math in June 2025. Its merged fix covers unweighted same-sign and opposite-sign coordinates. The previous SciPy report by sauravsingla concerned taking the absolute value of the smallest **integer**, and Kaushik Gunasekaren’s fix correctly handles that input. Searches of SciPy issues, pull requests, release notes and development history found no applicable SciPy fix for the floating cases or the order of operations in its weighted kernel as of December 5, 2026 UTC. The unweighted error also reproduced in a scikit-learn development build. [Original Apache report](https://issues.apache.org/jira/browse/MATH-1678) · [Merged Apache fix](https://github.com/apache/commons-math/pull/336) · [SciPy integer fix](https://github.com/scipy/scipy/pull/26492) · [Prior-art review](evidence/prior-art.md) · [Search results](evidence/searches.json) · [Registry review](https://github.com/1337isnot1337/scientific-correctness/issues/94)

## Independent review

**The nearest-neighbor error is confirmed. The weighted patch needs further work.** The revised draft gives the correct neighbor at both scales. All 55 scalar and pairwise comparisons passed, and all 2,016 checks on a signed grid matched the correctly rounded exact rational result. In an independent build of the same patch, the complete distance test module passed 906 tests with 7 skips. [Grid comparison](evidence/grid-patched.txt) · [Independent patch review](evidence/patch-review/REVIEW.md) · [Build and replay instructions](evidence/commands.md)

The draft halves both real coordinates when either magnitude exceeds half the largest representable value. This leaves the mathematical ratio unchanged and keeps both its numerator and denominator in range. The compiled weighted path keeps SciPy’s existing multiplication order when the weighted numerator is a normal floating-point number. Otherwise it computes the ratio first. This revision restored all 36 correctly finite results that the first draft had changed to infinity in a sweep of 17,578 two-coordinate cases. It also restored 3,061 finite results that the unpatched build had lost. [Patch with regression tests](fix.patch) · [Baseline sweep](evidence/patch-review/actual-rounding-clean.txt) · [Revised sweep](evidence/patch-review/actual-rounding-v2.txt)

**In 205 cases from that sweep, the baseline correctly returned infinity and the revised draft returned a finite value.** Rounding each coordinate’s contribution before adding them can leave the computed sum just below the overflow threshold. One example has an exact sum almost one full binary64 spacing above the largest finite number. Both patched pairwise APIs return the largest finite number. The sweep deliberately targets this boundary and gives no estimate of how often it occurs in ordinary data. [Short example](evidence/sum-example.py) · [Baseline output](evidence/sum-example-head.txt) · [Patched output](evidence/sum-example-patched.txt)

In a single-core benchmark of 768 observations with 32 coordinates, the revised native pairwise calculation took about twice as long unweighted and nearly three times as long weighted. The review also records separate limitations of complex coordinates, subnormal arithmetic in CPU JAX, and non-NumPy weights passed to callable `cdist`. This draft covers real coordinates. [Timings](evidence/final-timings.txt) · [Backend results](evidence/backends-patched.txt) · [Complex examples](evidence/patch-review/complex_limits.py)
