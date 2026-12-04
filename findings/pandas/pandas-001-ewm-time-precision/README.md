# pandas time-based EWM loses short intervals and fractional half-lives

Both cases reproduce on pandas main at
`4e25e60b8bf6b16f6c871a757c8b6d55f54f8629`. The local compiled wheel
identifies itself as `0+untagged.1.g4e25e60` because it was built
from a shallow checkout. It ran on CPython 3.12 with NumPy 2.5.5.
[Development source](https://github.com/pandas-dev/pandas/blob/4e25e60b8bf6b16f6c871a757c8b6d55f54f8629/pandas/core/window/ewm.py#L96-L124) · [Main verification](evidence/current-main.tsv) · [Wheel build](evidence/build.log)

## Reproduce

```python
import pandas as pd

values = pd.Series([0.0, 1.0])
times = pd.date_range("2026-01-01", periods=2, freq="ns")
print(values.ewm(times=times, halflife="1ns").mean().iloc[-1])

times = pd.date_range("2026-01-01", periods=2, freq="us", unit="us")
print(values.ewm(times=times, halflife="500ns").mean().iloc[-1])
```

With the default `adjust=True`, the final weighted mean of
`[0, 1]` is `1 / (1 + 2**(-delta / half_life))`.
The elapsed intervals equal one and two half-lives respectively,
so the exact answers are `2/3` and `4/5`. The reproducer calculates
these independently with Python fractions.
[Documented weights](https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.ewm.html)

| Input | Unpatched main | Exact reference | Patched |
| --- | ---: | ---: | ---: |
| 1 ns between observations at the Unix epoch, 1 ns half-life | 0.6666666666666666 | 2/3 | 0.6666666666666666 |
| 1 ns between observations in 2026, 1 ns half-life | 0.5 | 2/3 | 0.6666666666666666 |
| 1 µs between observations, 500 ns half-life | 1.0 | 4/5 | 0.8 |

The third row also emits a divide-by-zero warning on unpatched
main. [Reproducer](reproduce.py) · [Before](evidence/ewm-before.txt) · [After](evidence/ewm-after.txt)

## Root cause and patch

`_calculate_deltas` converts absolute integer timestamps to
float64 before subtraction. The adjacent nanosecond timestamps
in 2026 round to the same float. The same helper converts the
half-life to an integer number of timestamp units, truncating
500 ns to zero for an array with microsecond resolution.

The draft subtracts integer timestamp ticks first and converts
only the differences to float. A sign check detects when a
difference exceeds the int64 range and wraps. The draft
recomputes those differences in floating point. It expresses
the half-life in floating-point timestamp units, preserving
fractional ticks. [Patch](fix.patch)

## Prior art and upstream status

PR #56262 added support for timestamp units other than
nanoseconds. Its diff introduced the integer unit conversion.
I found no mention of a half-life finer than the timestamps in
that review or the GitHub issue and PR searches. PR #40952
previously reworked time-based EWM and GroupBy. Issue #66523
concerns the weighting of missing samples for `adjust=False`.
I found no public report reproducing either precision failure
in the sources searched.
[Non-nanosecond inputs](https://github.com/pandas-dev/pandas/pull/56262) · [GroupBy PR](https://github.com/pandas-dev/pandas/pull/40952) · [Missing-value report](https://github.com/pandas-dev/pandas/issues/66523) · [Search log](evidence/ewm-prior-art.txt)

## Verification

The two new short-interval cases fail on unpatched main and pass
with the draft. A third case covers adjacent timestamps whose
mathematical difference exceeds int64. The full EWM test module
reported 303 passes and 28 skips. The full window suite with
SciPy installed reported 9,051 passes, 53 skips, and one expected
failure. PyArrow was omitted from the
test environment because its version check rejects the shallow
build's `0+untagged` version. The draft passes pandas' pinned Ruff
lint and format checks, and it applies to the recorded main commit.
[Failing regressions](evidence/ewm-regression-before.txt) · [Patched EWM tests](evidence/ewm-tests.txt) · [Full window suite](evidence/window-tests.txt)

The draft is local and has received no human review.

[Review PANDAS-001](https://github.com/1337isnot1337/scientific-correctness/issues/16) · [Default-branch comparison](../../../prior-art/default-branches.md#pandas-001)

## Supplemental investigation

The timestamp study includes signed-interval controls and the groupby window suite. [Reproduction and draft patch](supplemental/pandas-ewm-timestamp-precision/README.md)
