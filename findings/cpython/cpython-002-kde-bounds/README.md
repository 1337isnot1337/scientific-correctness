# CPYTHON-002 · Bounded kernel density estimates can return probabilities below zero or above one

A uniform kernel around a single observation is a uniform distribution on the interval from the observation minus the bandwidth to the observation plus the bandwidth. Python 3.15.2 and CPython main on December 4, 2026 returned −0.16666666666666663 below that interval and 1.1666666666666665 above it. With integer nanosecond coordinates, the same search can omit observations inside the interval. [Review issue #72](https://github.com/1337isnot1337/scientific-correctness/issues/72) · [Python documentation](https://docs.python.org/3.15/library/statistics.html#statistics.kde) · [Tested implementation](https://github.com/python/cpython/blob/47a261dafc5b84bc1e639d017286e51c1a503183/Lib/statistics.py#L1051-L1084)

## Two examples

```python
from math import nextafter, ulp
from statistics import kde

observation = nextafter(1.0, 2.0)
h = 0.75 * ulp(1.0)
print(kde([observation], h, 'uniform', cumulative=True)(1.0))
# -0.16666666666666663    expected 0.0

epoch = 1_700_000_000_000_000_000
print(kde([epoch + 1], 2, 'uniform', cumulative=True)(epoch))
# 0.0                    expected 0.25
```

In the first example the query is exactly one floating-point step below the observation, and the kernel reaches only three quarters of that distance. The entire probability mass lies above the query. Reversing the observation and query puts the entire mass below it. In the second example the distribution runs from `epoch − 1` to `epoch + 3`. The query is exactly one quarter of the way through that interval. Subtracting the epoch from both inputs restores the correct result in the original implementation. [Reproducer with exact rational reference](reproduce.py) · [Python 3.15.2 output](evidence/release.txt) · [Main output](evidence/main.txt)

## Cause and draft

The implementation searches the sorted observations between `x - bandwidth` and `x + bandwidth`, inclusive. Rounding a search limit outward can admit an observation outside the kernel's support. Python then evaluates the kernel formula outside its defining interval. The triangular kernel even returns a negative density in the first example. For integer timestamps, multiplying an integer bandwidth by the floating-point support radius (1.0) also turns the limits into floats. Both limits can then round to the same timestamp, omitting observations that belong in the sum. [Source](https://github.com/python/cpython/blob/47a261dafc5b84bc1e639d017286e51c1a503183/Lib/statistics.py#L1059-L1083)

The draft shares one closed-interval search between the density and cumulative functions. At ordinary magnitudes it checks ties at a rounded endpoint using the residual of the addition. At large magnitudes it compares the exact coordinates and uses them for distances, preserving integer nanoseconds even with a mixture of integer and floating-point coordinates. Points exactly at a boundary keep the established inclusive behavior. [Patch and regression tests](fix.patch) · [Patched output](evidence/patched.txt)

The two new test methods produced 15 failing subtests on the original module. After applying the patch to a clean checkout, all 407 tests in the statistics suite passed with CPU-intensive tests enabled. The additional controls cover 295 queries against exact uniform densities and probabilities, plus 156 translation checks across all six bounded kernels. In the local timing run, a wide continuous-data query took about the same time and the other three workloads took 20% to 36% longer. The timestamp measurements include the change in which observations contribute to a query. [Baseline failures](evidence/baseline-tests.txt) · [Suite and replay commands](evidence/commands.md) · [Numerical controls](verify.py) · [Control results](evidence/controls.txt) · [Local timings](evidence/timings.txt)

## Upstream history

The original proposal and implementation introduced the sorted-window search. Subsequent work added the CDF and improved polynomial evaluation and inverse-CDF accuracy. The upstream tests explicitly include both endpoints of the uniform kernel. A later report addresses when a mutated sample refreshes the cached sort, and another covers overflow in the unbounded logistic and sigmoid kernels. The examples here use a fixed sample and bounded kernels. [Original proposal](https://github.com/python/cpython/issues/115532) · [Implementation](https://github.com/python/cpython/pull/115863) · [CDF addition](https://github.com/python/cpython/pull/117033) · [Polynomial accuracy](https://github.com/python/cpython/pull/119910) · [Inverse CDF](https://github.com/python/cpython/pull/124637) · [Cache report](https://github.com/python/cpython/issues/154942) · [Unbounded kernel report](https://github.com/python/cpython/issues/158631)

On December 4, 2026 the review covered the current development source, 17 issue/PR and commit searches, nine relevant threads, the last 100 commits touching the module, the release changelog, and public web searches for negative density, rounded boundaries and observations outside the support. No earlier report or fix for these support-selection errors surfaced. One cross-project search returned this registry's own tracking issue. Independent review is open here. [Query results, upstream threads and changelog matches](evidence/prior-art.json) · [Python changelog](https://docs.python.org/3.15/whatsnew/changelog.html)
