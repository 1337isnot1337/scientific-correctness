# SCIPY-020 · Standardized Euclidean distance overflows for small positive variances

`scipy.spatial.distance.seuclidean` returns infinity for a residual of exactly one standard deviation when the supplied variance is positive but its reciprocal exceeds the floating-point range. When the residual is zero, the same variance makes the distance NaN. These outputs can turn finite distances into apparent outliers or cause coincident observations to be dropped as missing.

## Reproduction

The affected code was reproduced on SciPy development `main` at `6f9fede65849b39db0dc2526a640e44b2fa08e2c`, verified against the upstream default branch on December 5, 2026 UTC. The experiment used the exact Python distance implementation and Array API helpers from that commit over the official development wheel `2.0.0.dev0+git20261201.9542bb9`. The native distance sources were identical between the two commits. The machine used Python 3.12.3 and NumPy `2.6.0.dev0+git20261129.61ae52f`. [Pinned implementation](https://github.com/scipy/scipy/blob/6f9fede65849b39db0dc2526a640e44b2fa08e2c/scipy/spatial/distance/_distance.py#L895-L936) · [Source verification](evidence/source-check.txt)

```python
from math import ldexp
from scipy.spatial.distance import seuclidean

step = ldexp(1.0, -512)
V = [ldexp(1.0, -1024)]
print(seuclidean([step], [0.0], V))  # inf; expected 1.0
print(seuclidean([0.0], [0.0], V))   # nan; expected 0.0
```

The one-coordinate formula reduces to `abs(u - v) / sqrt(V)`. Here `sqrt(V)` is exactly `2**-512`. The [standalone reproducer](reproduce.py) computes the documented squared distance with Python's exact rational arithmetic before taking the square root. The compiled `cdist` metric with the same explicit variance also returns the expected values for these inputs.

| Residual | Variance | Exact reference | Current `seuclidean` | `cdist` control | Patched `seuclidean` |
| --- | --- | ---: | ---: | ---: | ---: |
| `1` | `1` | 1 | 1 | 1 | 1 |
| `2**-512` | `2**-1024` | 1 | Inf | 1 | 1 |
| `0` | `2**-1024` | 0 | NaN | 0 | 0 |

The unpatched function emits a reciprocal overflow warning in the last two rows and an invalid multiplication warning in the final row. [Baseline output](evidence/repro-head.txt) · [Patched output](evidence/repro-patched.txt)

## Cause and draft fix

`seuclidean` passes `1/V` as weights to `euclidean`. The reciprocal `2**1024` exceeds binary64's largest finite number. The weighted norm then takes the square root of infinity and multiplies it by the residual, producing infinity for a nonzero residual and NaN for a zero residual.

The draft validates variances through the existing backend-aware helper, divides the residuals by `sqrt(V)`, and uses the same last-axis vector norm as the old weighted implementation. It covers the Python `seuclidean` entry point and its batched form. The analytic regression fails with `[inf, nan, inf]` on both NumPy and Array API Strict before the change and passes with `[1, 0, 2]` afterward. The full distance test module finished with **1,154 passed and 9 skipped** on those backends. [Draft patch and regression](fix.patch) · [Before](evidence/test-head.txt) · [After](evidence/test-regression-patched.txt) · [Full test output](evidence/test-patched.txt) · [Commands](evidence/commands.md)

## Upstream status

A December 5, 2026 UTC search of SciPy's open and closed issues, PRs, indexed comments, release notes, and current source found related work on the metric. The searches found no previous report or proposed fix for the positive-variance reciprocal overflow in `seuclidean`. [Search results](evidence/upstream-check.txt)

- The merged Array API PR kept `1/V`. Its reviewer discussed promoting lists and integer arrays before evaluating that expression. [PR #26460 and review](https://github.com/scipy/scipy/pull/26460#discussion_r4335118289)
- The proposed C++ implementation changes `cdist` and `pdist` and evaluates the squared residual divided by the variance. The overflow discussion in that PR concerns the norm used for cosine distance. [PR #21263 discussion](https://github.com/scipy/scipy/pull/21263#issuecomment-2251367073)
- The open `pdist` and `cdist` discrepancy concerns how the defaults estimate variance and covariance. The earlier variance-dtype fix concerns passing an explicit non-double variance array, and the formula report concerns the rendered documentation. [Issue #9555](https://github.com/scipy/scipy/issues/9555) · [PR #11171](https://github.com/scipy/scipy/pull/11171) · [Issue #18271](https://github.com/scipy/scipy/issues/18271)

[Registry review #83](https://github.com/1337isnot1337/scientific-correctness/issues/83)
