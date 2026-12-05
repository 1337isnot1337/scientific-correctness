# ASTROPY-003 · Kuiper false positive probabilities fail below the minimum score

`astropy.stats.kuiper_false_positive_probability(D, N)` applies a formula that is valid only for 1/N ≤ D < 2/N to every D below 2/N. Every sample of N points has a Kuiper statistic of at least 1/N, so any score up to 1/N has a false positive probability of exactly one. For smaller D the function instead returns values above one for even N, values below one for odd N, zero for N = 1, and complex numbers for the non-integer effective sizes used by `kuiper_two`. As a result, `kuiper_two` reports a false positive probability of 0 for two identical samples of two points, 0.333 for identical samples of six, 1.0036 for identical samples of twenty, and 1 − 0.767i for interleaved samples of three.

## Reproduction

The affected function was reproduced on Astropy development `main` at `49b93477f921b42e10541771cf1525d27efc5fcb`, installed from source on December 5, 2026 UTC, and on the released package 8.0.3. The Kuiper functions are identical between the two revisions. The machine used Python 3.14.10, NumPy 2.5.5 and SciPy 1.18.1. [Pinned implementation](https://github.com/astropy/astropy/blob/49b93477f921b42e10541771cf1525d27efc5fcb/astropy/stats/funcs.py#L1369-L1373) · [Source verification](evidence/source-check.txt)

```python
import numpy as np
from astropy.stats import kuiper_false_positive_probability, kuiper_two

print(kuiper_false_positive_probability(0.0, 10))      # 1.0036288; expected 1
print(kuiper_two(np.arange(6.0), np.arange(6.0)))      # (0.0, 0.3333...); expected (0, 1)
print(kuiper_two(np.array([1.0, 3.0, 5.0]), np.array([2.0, 4.0, 6.0])))
# (0.3333..., (1-0.767...j)); expected (1/3, 1)
```

For sorted points with model CDF values u₁ ≤ … ≤ u_N, D⁺ ≥ i/N − u_i and D⁻ ≥ u_i − (i − 1)/N for the same i. The Kuiper statistic V = D⁺ + D⁻ is therefore at least 1/N, so P(V ≥ D) = 1 for D ≤ 1/N. `kuiper_two` passes the two-sample statistic to the same function with the effective size Ne = n₁n₂/(n₁ + n₂). In the examples below, D is the smallest score the two sample sizes allow, so the exact two-sample false positive probability is also 1. The [standalone reproducer](reproduce.py) also checks P(V ≥ D) against 400,000 simulated uniform samples for D above 1/N, where the existing formulas agree with simulation. The smallest simulated V was above 1/N for every N.

| Call | D | N or Ne | Exact | Current | Patched |
| --- | ---: | ---: | ---: | ---: | ---: |
| `kuiper_false_positive_probability(D, 3)` | 0 | 3 | 1 | 0.3333 | 1 |
| `kuiper_false_positive_probability(D, 5)` | 0 | 5 | 1 | 0.808 | 1 |
| `kuiper_false_positive_probability(D, 10)` | 0 | 10 | 1 | 1.0036288 | 1 |
| `kuiper([0.3])`, one point | 1 | 1 | 1 | 0 | 1 |
| `kuiper_two`, identical samples of 2 | 0 | 1 | 1 | 0 | 1 |
| `kuiper_two`, identical samples of 6 | 0 | 3 | 1 | 0.3333 | 1 |
| `kuiper_two`, identical samples of 20 | 0 | 10 | 1 | 1.0036288 | 1 |
| `kuiper_two`, 4 values and the same values repeated 3 times | 0 | 3 | 1 | 0.3333 | 1 |
| `kuiper_two`, interleaved samples of 3 | 1/3 | 1.5 | 1 | 1 − 0.767i | 1 |

[Baseline output on main](evidence/repro-head.txt) · [Patched output](evidence/repro-patched.txt) · [Release 8.0.3 output](evidence/repro-release-8.0.3.txt)

## Cause and draft fix

The first branch returns 1 − N!(D − 1/N)^(N−1) whenever D < 2/N. This is the exact distribution for 1/N ≤ D < 2/N. Below 1/N the base D − 1/N is negative. An odd exponent (even N) makes the result exceed one, an even exponent (odd N) makes it fall below one, and a fractional exponent produces a complex number. For N = 1 the exponent is zero, so the expression is 0 for every D, including the only attainable score D = 1.

The draft returns 1.0 for D ≤ 1/N before the existing formulas. Results for larger D are unchanged. The two-sample probability remains the approximation documented by `kuiper_two`, and is now bounded by one and never complex in this region.

The regression checks D = 0, 1/(2N) and 1/N for N = 1, 1.5, 3, 5, 10 and 20, and identical samples of 2, 3, 6, 10 and 20 points in `kuiper_two`. All 11 cases fail on main and pass with the patch. The `astropy.stats` test suite finished with **11 failed, 449 passed and 8 skipped** on main, the failures being the new cases, and **460 passed and 8 skipped** with the patch. Ruff check and format pass on both changed files. [Draft patch and regression](fix.patch) · [Before](evidence/test-head.txt) · [After](evidence/test-patched.txt) · [Suite before](evidence/stats-head.txt) · [Suite after](evidence/stats-patched.txt) · [Commands](evidence/commands.md)

## Upstream status

A December 5, 2026 UTC search of Astropy issues, pull requests and the history of `funcs.py` found earlier corrections to this function, but no report about scores below 1/N, identical samples, probabilities above one or complex results. [Search results](evidence/upstream-check.txt)

- [Issue #7968](https://github.com/astropy/astropy/issues/7968) reported negative probabilities for N close to 1. Its example evaluated D from 1/N upward. [PR #7975](https://github.com/astropy/astropy/pull/7975) corrected the formulas against Paltani (2004) and Stephens (1965) and added a check that probabilities lie in [0, 1] over that range.
- [Issue #12833](https://github.com/astropy/astropy/issues/12833) reported NaN from `kuiper_two` for large samples. [PR #12896](https://github.com/astropy/astropy/pull/12896) fixed the overflowing binomial coefficients in the large-D branch.
- [Issues #12240](https://github.com/astropy/astropy/issues/12240) and [#12244](https://github.com/astropy/astropy/issues/12244) asked how to interpret the statistic and the false positive probability.

[Registry review #93](https://github.com/1337isnot1337/scientific-correctness/issues/93)
