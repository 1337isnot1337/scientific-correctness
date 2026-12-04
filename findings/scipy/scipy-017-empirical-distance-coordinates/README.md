# SCIPY-017 · Empirical distances lose displacement between integer coordinates

SciPy 1.18.1 and development commit `cbeb908` report zero Wasserstein distance between point masses one nanosecond apart. Moving the time origin to zero restores the correct distance of one. In two dimensions, a displacement of (3, 4) is reported as 4 instead of 5. Both distributions have a single observation and unit mass. [Review issue #73](https://github.com/1337isnot1337/scientific-correctness/issues/73) · [SciPy release](https://pypi.org/project/scipy/1.18.1/) · [Development revision](https://github.com/scipy/scipy/commit/cbeb90887cc95b6bf76c7f7c9b3aa8cfcbb7afeb)

```python
from scipy import stats

epoch = 1_700_000_000_000_000_000
print(stats.wasserstein_distance([epoch], [epoch + 1]))            # 0.0
print(stats.energy_distance([epoch], [epoch + 1]))                 # 0.0
print(stats.wasserstein_distance_nd([[epoch, 0]], [[epoch+3, 4]])) # 4.0
```

| Input | Exact answer | SciPy 1.18.1 and development |
| --- | ---: | ---: |
| Wasserstein distance between adjacent timestamps | 1 | 0 |
| Energy distance between those timestamps | √2 | 0 |
| Wasserstein distance for the (3, 4) displacement | 5 | 4 |
| Two equal-weight atoms, only one moves by one unit | 0.5 | 0 |

For point masses, every unit of mass must travel the distance between the points. Energy distance is the square root of twice that separation, since both within-distribution separations are zero. In the last row, the common atom stays in place and half the mass travels one unit. For timestamp data, subtracting a common epoch while the observations are still integers gives the correct relative coordinates. The reproducer includes this control. [Wasserstein definition](https://docs.scipy.org/doc/scipy/reference/generated/scipy.stats.wasserstein_distance.html) · [Energy distance definition](https://docs.scipy.org/doc/scipy/reference/generated/scipy.stats.energy_distance.html) · [Reproducer](reproduce.py) · [Stable output](evidence/release.txt) · [Development output](evidence/baseline.txt)

## Cause and draft

The shared validator converts observations to binary64. Its spacing near this epoch is 256 nanoseconds, so the endpoints can become identical before sorting, subtracting, or building transport costs. The one-dimensional Wasserstein and energy calculations consequently integrate over an interval of width zero. The multidimensional solver receives a ground distance of 4 because the first coordinate's displacement has already been lost. [Validation and one-dimensional integration](https://github.com/scipy/scipy/blob/cbeb90887cc95b6bf76c7f7c9b3aa8cfcbb7afeb/scipy/stats/_stats_py.py#L10160-L10238) · [Multidimensional costs](https://github.com/scipy/scipy/blob/cbeb90887cc95b6bf76c7f7c9b3aa8cfcbb7afeb/scipy/stats/_stats_py.py#L9875-L9924)

The draft retains a common integer dtype through ordering. It computes the unsigned magnitude of each gap before converting it to floating point, including gaps across the signed boundary. When mixed inputs would lose an integer during conversion, it uses exact coordinates for ordering and subtraction. Multidimensional costs use the preserved coordinate differences. The public functions still return floating-point distances. [Patch and regression tests](fix.patch) · [Patched output](evidence/patched.txt)

The independent checks use exact rational masses and coordinates. They match sorted masses directly for one-dimensional transport, evaluate the expectation formula for energy, and enumerate assignments for small multidimensional examples. The evidence includes 315 one-dimensional comparisons, 48 optimal-assignment comparisons, and an overflow control. All 11 new regression cases failed on the original module. All 163 selected tests passed on the draft, including the existing suites for all three public functions. Across the full statistics test file, 1,377 passed, 24 were skipped and three had expected failures. The two timestamp timing cases took 6% and 8% longer on this machine. [Verification script](verify.py) · [Numerical results](evidence/independent.txt) · [Replay instructions](evidence/commands.md) · [Original test results](evidence/baseline-tests.txt) · [Patched test results](evidence/patched-tests.txt) · [Local timings](evidence/timings.txt)

## Upstream history

Swapnil-J20 previously reported distances lost when very small probability weights round away. A merged change fixed an energy-distance underflow. Two open Wasserstein proposals compute cumulative probabilities more accurately. I ran the coordinate validator from each proposal's head on the two integer timestamps. Both returned identical coordinates before their proposed calculations. A separate open issue reports a negative multidimensional distance caused by solver tolerances on exactly representable coordinates. The one-dimensional example above requires no optimization solver. [Weight report](https://github.com/scipy/scipy/issues/26254) · [Merged energy fix](https://github.com/scipy/scipy/pull/26255) · [First Wasserstein proposal](https://github.com/scipy/scipy/pull/26310) · [Second proposal](https://github.com/scipy/scipy/pull/26311) · [Validator outputs](evidence/proposed-validators.txt) · [Multidimensional solver report](https://github.com/scipy/scipy/issues/26490)

The December 4, 2026 search covered 17 issue, pull-request and commit queries, the original implementations, the file's recent history, release notes and public web searches for integer-coordinate and timestamp rounding. I found no earlier SciPy report or fix for this coordinate conversion. The earlier small-weight Wasserstein example still reproduces on this draft and remains tracked upstream. [Searches, dates and upstream links](evidence/prior-art.json) · [Original 1D implementation](https://github.com/scipy/scipy/pull/7563) · [Original ND implementation](https://github.com/scipy/scipy/pull/20024) · [Small-weight control](evidence/known-weight-case.txt)
