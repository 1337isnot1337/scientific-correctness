# scikit-learn F-beta overflows when it squares beta

The compiled scikit-learn `1.10.dev0` build from main at
`5f8d767e4c65cf91f55486738ddbed226d71c7db` returned an F-beta
score of 1 for `np.int8(16)` when the exact answer was `257/385`.
The dependency versions were NumPy 2.5.5 and SciPy 2.0.0.dev0
on CPython 3.12. The [main pin](evidence/current-main.tsv) was checked against
GitHub after testing. [Source on main](https://github.com/scikit-learn/scikit-learn/blob/5f8d767e4c65cf91f55486738ddbed226d71c7db/sklearn/metrics/_classification.py#L2178-L2215)

## Reproduce

```python
import numpy as np
from sklearn.metrics import fbeta_score

print(fbeta_score([1, 1, 1, 0], [1, 1, 0, 0], beta=np.int8(16)))
```

There are two true positives, one false negative, and zero false
positives. From the documented definition,
`F_beta = 2(1 + beta²)/(2 + 3 beta²)`. The reproducer evaluates this
with Python's exact `Fraction` arithmetic and rounds the final result
to float64. [API formula](https://scikit-learn.org/dev/modules/generated/sklearn.metrics.fbeta_score.html)

| Beta | Unpatched main | Exact, rounded to float64 | Patched |
| --- | ---: | ---: | ---: |
| Python `16` | 0.6675324675324675 | 0.6675324675324675 | 0.6675324675324675 |
| `np.int8(16)` | 1.0 | 0.6675324675324675 | 0.6675324675324675 |
| `np.int8(12)` | 0.6646706586826348 | 0.6682027649769585 | 0.6682027649769585 |
| `np.float16(300)` | NaN | 0.6666691357841794 | 0.6666691357841794 |
| Python `1e154` | NaN | 0.6666666666666666 | 0.6666666666666666 |
| Python `1e200` | `OverflowError` | 0.6666666666666666 | 0.6666666666666666 |

For a finite nonzero beta, a class with either prediction support
or true support and zero true positives has F-beta of zero.
A case with `beta=1e-200` instead returned 1 under
`zero_division=1.0` when its only support was rounded away.
The patch returns zero. [Reproducer](reproduce.py) · [Before](evidence/before.txt) · [After](evidence/after.txt)

## Root cause and patch

`precision_recall_fscore_support` squares beta before widening
the confusion-matrix counts. Under NumPy 2 scalar promotion,
`np.int8(16) ** 2` wraps to zero without a warning.
`np.float16(300) ** 2` overflows to infinity. The subsequent casts of the
counts happen after this loss. A large Python float can overflow when
squared or when its finite square is multiplied by the counts.

The draft promotes NumPy scalar beta values before arithmetic and
uses the reciprocal squared for beta above one. Dividing numerator
and denominator by beta squared bounds the coefficients. The
denominator stays defined for finite beta when the only positive
support underflows after scaling and the true-positive count is zero.
The exact `beta=0` and `beta=inf` branches still compute precision and
recall, respectively. [Patch](fix.patch)

## Prior art and upstream status

Lodestar issue **#1540**, filed September 29, 2026, already reproduced
the scikit-learn `OverflowError` at `beta=1e200`. Its PR #1560 adopted
a corresponding input refusal in Lodestar for compatibility.
Replaying the value on scikit-learn main produced the same error.
I found no matching scikit-learn issue, PR, commit, Discussion, or
release note addressing it in the searched sources. I found no
public report of the narrow NumPy scalar cases in those searches.
[Lodestar report](https://github.com/CyrilB1531/lodestar/issues/1540) · [Lodestar PR](https://github.com/CyrilB1531/lodestar/pull/1560) · [GitHub queries](evidence/search-github.txt)

Scikit-learn previously added the explicit zero and infinity
endpoints. A later review discussed Array API casting of the
counts. The confusion-count formula itself came from a fix for
the handling of `zero_division=1`. I checked these changes for
beta overflow and underflow. [Endpoint PR](https://github.com/scikit-learn/scikit-learn/pull/13231) · [Array API review](https://github.com/scikit-learn/scikit-learn/pull/30395#discussion_r1900809966) · [Zero-division PR](https://github.com/scikit-learn/scikit-learn/pull/27577)

## Verification

Six regressions fail on unpatched main and pass with the patch.
The classification module ran 254 passing tests and 30 skips on
unpatched main, then 260 passing tests and 30 skips with the draft.
Both runs filter the sparse-matrix migration warnings emitted by
the SciPy development dependency. That filter keeps the
classification tests' own warning assertions active.
The selected common metrics suite had 373 passes and 780 skips.
The extreme beta examples were also checked with Array API Strict.
The patch applies cleanly to the recorded main commit and passes
the repository's pinned Ruff checks.
[Regression failures](evidence/regression-before.txt) · [Baseline suite](evidence/classification-baseline.txt) · [Patched suite](evidence/classification-tests-filtered.txt) · [Common metrics suite](evidence/common-tests.txt)

The draft is local. It includes AI-assisted code and has received
no human review.

[Review SKLEARN-001](https://github.com/1337isnot1337/scientific-correctness/issues?q=is%3Aissue+SKLEARN-001+in%3Atitle) · [Default-branch comparison](../../../prior-art/default-branches.md#sklearn-001)
