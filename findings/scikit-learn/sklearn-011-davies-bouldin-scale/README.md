# Changing length units makes two Davies–Bouldin scores falsely tie at zero

scikit-learn gives different scores to two partitions of the same four points when the coordinates are in nanometres. Converting every coordinate to metres makes both partitions appear to achieve the best possible score. This reproduces without warnings on the latest PyPI release, 1.9.1, and a native build of the current main branch on December 4, 2026 (America/Chicago). [Development revision](https://github.com/scikit-learn/scikit-learn/commit/cd3a99f59da7d2b328ecd80b2de4b1acb0062103) · [Build and wheel verification](evidence/build.txt)

| Coordinates | Labels | Expected | Release and main | Draft |
| --- | --- | ---: | ---: | ---: |
| 0, 1, 3, 4 nm | 0, 0, 1, 1 | ⅓ | 0.333333 | 0.333333 |
| 0, 1, 3, 4 nm | 0, 1, 0, 1 | 3 | 3 | 3 |
| Same points in metres | 0, 0, 1, 1 | ⅓ | **0** | 0.333333 |
| Same points in metres | 0, 1, 0, 1 | 3 | **0** | 3 |

Run this example with either unmodified version. The full reproducer also calculates an exact rational reference from the stored coordinates. [Reproducer](reproduce.py) · [Release output](evidence/repro-release.txt) · [Main output](evidence/repro-head.txt) · [Draft output](evidence/repro-patched.txt)

```python
import numpy as np
from sklearn.metrics import davies_bouldin_score

x = np.array([0., 1., 3., 4.])[:, None]
for scale in (1., 1e-9):
    print([davies_bouldin_score(x * scale, labels)
           for labels in ([0, 0, 1, 1], [0, 1, 0, 1])])
```

For two clusters the index is the sum of their mean distances to their own centroids, divided by the distance between the centroids. The adjacent pairs have mean distances 0.5 and 0.5 and centroid separation 3. The interleaved pairs have mean distances 1.5 and 1.5 and separation 1. Changing the unit multiplies the numerator and denominator by the same factor. The ordering should hold at either scale. [Documented formula](https://github.com/scikit-learn/scikit-learn/blob/cd3a99f59da7d2b328ecd80b2de4b1acb0062103/doc/modules/clustering.rst#L2055-L2083) · [Davies and Bouldin, 1979](https://doi.org/10.1109/TPAMI.1979.4766909)

## Why zero is returned

The implementation returns zero when every within-cluster distance average is close to zero **or** every centroid separation is close to zero. Comparing against zero leaves an absolute tolerance of `1e-8` in the units of the coordinates. Either condition can discard a positive result on its own. With `s = 2**-30`, adjacent-pair labels on `[0, s, 1, 1+s]` should give `s`. The same labels on `[-1, 1, -1+s, 1+s]` should give `2/s = 2147483648`. Main returns zero for both. [Implementation](https://github.com/scikit-learn/scikit-learn/blob/cd3a99f59da7d2b328ecd80b2de4b1acb0062103/sklearn/metrics/cluster/_unsupervised.py#L463-L485) · [Tolerance definition](https://github.com/scikit-learn/scikit-learn/blob/cd3a99f59da7d2b328ecd80b2de4b1acb0062103/sklearn/externals/array_api_extra/_elementwise.py#L104-L112)

## Draft and verification

The draft evaluates distances from coordinate differences in a common power-of-two unit. It excludes exactly coincident computed centers according to the existing scoring convention. Compensated centroid sums and a clamp to the observed coordinate ranges help preserve genuine zero distances for repeated or reordered observations. Five focused cases fail on main. The patched clustering metric suite had 207 passes and 48 optional-backend skips. [Patch and regression tests](fix.patch) · [Baseline regressions](evidence/pytest-head.txt) · [Patched suite](evidence/pytest-patched.txt) · [Array API coverage](evidence/array-api-tests.txt)

All 648 supplemental comparisons passed on the draft, including 120 exact rational comparisons, 40 noncollinear two-dimensional cases evaluated with 80-digit decimal arithmetic, 480 zero-score controls and eight calls with explicitly dispatched Array API strict arrays on CPU. The run uses a relative tolerance of `5e-13` and requires exact zero for a zero reference. That tolerance can expose ordinary float32 rounding as well as larger errors in the baseline. [Reference checker](check_reference.py) · [Baseline comparisons](evidence/reference-head.txt) · [Patched comparisons](evidence/reference-patched.txt)

The compensated sums have a performance cost. On one CPU with 100,000 rows, 20 features and 10 clusters, the median of five calls rose from 10.7 to 34.9 ms. The 200-cluster example ran faster on the draft. GPU behavior and performance still need independent review. The scale tests cover uniform unit changes, including factors of `1e-180` and `1e180`. [Timing measurements](evidence/timing.txt) · [Timing script](evidence/timing.py) · [Replay instructions](evidence/commands.md)

## Earlier reports and fixes

The 2018 implementation by @logc already compared distances with zero using `allclose`. @lucmos later reported a division-by-zero warning, and @iansan5653's merged patch excluded exactly zero centroid separations. The Array API migration by @jaffourt retained the absolute-tolerance shortcut. [Original implementation](https://github.com/scikit-learn/scikit-learn/pull/10827) · [Warning report](https://github.com/scikit-learn/scikit-learn/issues/12611) · [Merged warning fix](https://github.com/scikit-learn/scikit-learn/pull/12760) · [Array API migration](https://github.com/scikit-learn/scikit-learn/pull/32693)

The closest discussion explicitly raises scale invariance for silhouette scores and asks whether Davies–Bouldin also needs investigation. The follow-up concerns a precomputed distance matrix with a nonzero diagonal. @sjtrny's Davies–Bouldin proposal addressing the diagonal closed without merging. Errors in the underlying Euclidean distance calculation also have prior reports. A separate open request concerns generalizing the index's distance powers. [Scale discussion](https://github.com/scikit-learn/scikit-learn/pull/12258#issuecomment-427236374) · [Davies–Bouldin follow-up](https://github.com/scikit-learn/scikit-learn/pull/12258#issuecomment-505753497) · [Diagonal proposal](https://github.com/scikit-learn/scikit-learn/pull/12409) · [Distance precision report](https://github.com/scikit-learn/scikit-learn/issues/9354) · [Generalization request](https://github.com/scikit-learn/scikit-learn/issues/25050)

The December 4 search covered open and closed issues and PRs, comments, commit history, release notes and pending changelog fragments. I found related prior work and no exact report or fix for the ordinary unit-conversion example. Independent review is open in the registry. [Queries and matches](evidence/prior-art.txt) · [Review #82](https://github.com/1337isnot1337/scientific-correctness/issues/82)
