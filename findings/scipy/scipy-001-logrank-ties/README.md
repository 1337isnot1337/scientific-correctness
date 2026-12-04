# SciPy logrank can report a false positive when event times are tied

I verified the error in a local build of
SciPy `2.0.0.dev0+git20261203.80a1a3e` from current main commit
`80a1a3efe377e0f0e68d247353b0cb80f49e3c0f`.
[Pinned source](https://github.com/scipy/scipy/blob/80a1a3efe377e0f0e68d247353b0cb80f49e3c0f/scipy/stats/_survival.py#L645-L685)

## Reproduce

Run [reproduce.py](reproduce.py) with the unpatched development build.
The example represents two cohorts of 80,000 subjects. At the first
time, 40,070 subjects from X and 39,930 from Y have an event.
Everyone else is right-censored at the second time. Risk sets and event
counts can be this large when cohorts are pooled and recorded times are
grouped. The example concentrates all events at a single time so the
variance can be verified in closed form.

| Implementation | Signed statistic | Two-sided p-value |
| --- | ---: | ---: |
| Unpatched main source | 2.221598817558578 | 0.02631042986384198 |
| Exact variance and normal approximation | 0.699997812496582 | 0.483928670560285 |
| Patched main source | 0.699997812496582 | 0.483928670560285 |

The reference conditions on 80,000 events out of 160,000 subjects, with
80,000 subjects in X. The hypergeometric distribution has mean 40,000
and variance `1600000000 / 159999`. The observed X count is 70 above
the mean. The reproducer uses Python's exact rational arithmetic for
the variance and the standard library's `math.erfc` for the two-sided
normal p-value specified by SciPy. The unpatched output crosses a 0.05
significance threshold. [SciPy logrank formula and p-value convention](https://docs.scipy.org/doc/scipy/reference/generated/scipy.stats.logrank.html)

## Root cause and fix

`logrank` multiplies four integer counts before dividing by the
denominator. Here the exact numerator is `40960000000000000000`.
Signed 64-bit arithmetic wraps it to `4066511852580896768`, which
produces variance 992.80695 instead of 10000.06250. The denominator
also multiplies integer counts and can overflow at larger risk-set sizes.

The [denominator check](denominator-check.py) uses 2.1 million
subjects and three events. The numerator fits in int64 and the
denominator exceeds its limit. Unpatched SciPy main returns NaN. The patch gives
p = 0.5637026759651802, within floating-point rounding of the exact
variance reference. [Unpatched development build](../../../prior-art/scipy-numpy/scipy-latest-main-denominator.txt) · [Patched development build](evidence/built-main-denominator-output.txt)

[fix.patch](fix.patch) starts both products in the variance formula
in float64. The regression tests the signed statistic and the
two-sided p-value through the public API. It failed on the original
development build and passed after applying the patch. The survival
and censored-data suites reported 36 passed and one skipped.
The skipped test checks behavior when Matplotlib is absent.
[Failing test](evidence/built-main-before-test.txt) · [Patched test run](evidence/built-main-after-test.txt)

Raw output is available for the
[unpatched development build](../../../prior-art/scipy-numpy/scipy-latest-main.txt) and
[patched development build](evidence/built-main-after-output.txt).

## Upstream status

An October 2026 scirust PR had already reported the exact SciPy
overflow while fixing the same calculation in Rust. Its published
example still fails on current SciPy main and matches the analytic
reference with the local patch. I found no corresponding SciPy issue
or fix. [scirust PR #1644](https://github.com/Memorithm/scirust/pull/1644) · [Prior art and search evidence](../../../prior-art/scipy-numpy/README.md#scipy-logrank-risk-set-variance)

The patch is a local draft. Nothing was submitted upstream.

[Review SCIPY-001](https://github.com/1337isnot1337/scientific-correctness/issues?q=is%3Aissue+SCIPY-001+in%3Atitle) · [Default-branch comparison](../../../prior-art/default-branches.md#scipy-001)
