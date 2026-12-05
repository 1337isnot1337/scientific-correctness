# Periodic interpolation can miss a knot even after reducing integer timestamps

For a fixed 365-day cycle measured in nanoseconds, five queries one nanosecond apart should give the values **[0, 1, 2, 3, 4]** on a straight ramp. NumPy 2.5.5 and development commit `c8fa8d8` give **[2, 2, 2, 4, 4]**. Computing the integer remainders first gives the same wrong result because the remainders themselves are near 2.5 × 10¹⁶. The combined draft recovers the ramp and the original short-period examples. [Original investigation](../README.md) · [Pinned NumPy source](https://github.com/numpy/numpy/tree/c8fa8d8b9a58d4286e5d6d8865da6011c46d45cf) · [Registry review](https://github.com/1337isnot1337/scientific-correctness/issues/77)

```python
import numpy as np

period = 365 * 86_400 * 10**9
queries = 25_000_000_000_000_000 + np.arange(5, dtype=np.int64)
knots = queries[[4, 0, 2]]
values = [4., 0., 2.]
print(np.interp(queries, knots, values, period=period))  # [2. 2. 2. 4. 4.]
```

All three sample points lie on the line whose value is the timestamp minus the first query timestamp. The remaining queries are exact midpoints. Around these coordinates the spacing between binary64 numbers is four nanoseconds. Converting the phases to binary64 merges sample positions before the interpolator chooses neighboring knots. On one local arc like this, callers can sort the knots, subtract the same integer origin from them and from the queries, and interpolate on the resulting offsets. This recovered the ramp on both tested NumPy versions. It applies when the queries are bracketed on that arc and the offsets fit exactly in binary64. [NumPy interpolation contract](https://numpy.org/doc/stable/reference/generated/numpy.interp.html) · [Reproducer](reproduce.py)

## Cases that distinguish the corrections

| Example | Exact answer | Unmodified development | First draft | Combined draft |
| --- | --- | --- | --- | --- |
| Evaluate four integer knots at themselves | [0, 1, 2, 3] | [3, 3, 3, 3] | [3, 3, 3, 3] | [0, 1, 2, 3] |
| Two pairs of adjacent knots, separated by 10¹⁸ ticks | [0, 1, 10, 11] | [0, 1, 11, 11] | [0, 1, 11, 11] | [0, 1, 10, 11] |
| Last knot in a cycle of 2⁵³ + 1 ticks | 9 | 9 | 1 | 9 |
| Queries one tick before zero and at zero, bracketed by knots at −1.5 and 0.5 | [−2, 0] | [−3, −3] | [1, −3] | [−2, 0] |
| One tick on either side of a zero crossing | [−2⁻⁵⁹, 0, 2⁻⁵⁹] | [0, 0, 0] | [0, 0, 0] | [−2⁻⁵⁹, 0, 2⁻⁵⁹] |

The last-knot example exposes a regression in the first draft. It correctly kept the phase 2⁵³, but the synthetic endpoint created by adding the period to phase zero rounded onto that same position and supplied the wrong sample value. [Release output](evidence/release.txt) · [Unmodified development output](evidence/clean.txt) · [First draft](evidence/first.txt) · [Combined draft](evidence/combined.txt)

## Combined patch

The patch applies directly to the pinned NumPy revision and incorporates the original correction. For a finite period greater than 2⁵³ and native integer queries or knots, the new calculation can choose the two bracketing knots using exact phases. Mixed floating and integer coordinates are represented in common power-of-two units. The implementation uses native signed 64-bit phase arithmetic when the scaled cycle fits, and Python integers for wider ranges. A query exactly on a knot takes that knot's stored value. For a query between knots, the implementation calculates the two circular distances, including across phase zero. [Combined implementation and regression tests](fix.patch)

Let `a` be the distance from the left knot to the query and `b` the distance from the query to the right knot. The answer for finite amplitudes is `(b × left_value + a × right_value) / (a + b)`. Calculating both distances preserves one-tick departures from a zero crossing. The patch uses binary64 directly when the products, sum and scaled denominator are exactly representable. Otherwise it forms that ratio with integer arithmetic and rounds the result to binary64. It evaluates the two components of complex amplitudes individually. The existing interpolation path handles queries strictly within the binary64 exact-integer range when the enclosing nonnegative knots also fit there. The new branch covers native integer inputs and floating partners up to binary64. [Independent fractional reference](verify.py)

## Verification and performance

Six of the seven new regression cases failed on the clean development build. All seven failed on the first draft. The combined patch passed all 15 regression cases from both investigations. The full `numpy/lib/tests` directory recorded 5,098 passes, 193 skips, three expected failures and one unexpected pass. The unexpected pass is the same object-array padding case documented in the original run. All three development environments used the same native extension. [Regression and suite results](evidence/tests.txt) · [Clean runtime](evidence/runtime-clean.txt) · [First-draft runtime](evidence/runtime-first.txt) · [Combined runtime](evidence/runtime-combined.txt) · [Replay commands](evidence/commands.md)

The independent reference uses fractions to sort phases, identify the containing segment, and interpolate its two endpoint values. All 16,613 public outputs matched at binary64 precision without a tolerance. The cases cover extrema of signed and unsigned 64-bit integers, different byte orders, subnormal amplitudes, half-way rounding, nonfinite queries and amplitudes, mixed and complex inputs, and periods up to 2⁸⁵ + 5. The earlier checks for 24,426 phases and 4,412 smaller-period interpolation outputs also passed. Another 224 comparisons with the first draft matched for returned bytes, dtype, shape, exceptions and warnings on the selected compatibility inputs. [Rational calculation](verify.py) · [New reference results](evidence/reference.txt) · [Original controls rerun](evidence/original-controls.txt) · [Compatibility script](evidence/compatibility.py) · [Compatibility results](evidence/compatibility.txt)

**Runtime remains a review question.** On one CPU, 100,000 clustered queries with integer-valued responses took 1.40 ms with the first draft and 11.16 ms with the combined draft. Floating responses on the same knots took 1.32 ms and 42.26 ms respectively. The small-coordinate control took 1.46 ms and 1.37 ms. These are medians of seven repeats of three calls each. The timing script includes additional sparse and mixed-coordinate cases. [Benchmark](evidence/timing.py) · [Measurements](evidence/timings.txt)

## Prior work and upstream status

The underlying loss of precision in ordinary timestamp interpolation has documented prior art. In 2020, jluttine showed that pandas gave different interpolated values when a series on a nanosecond DatetimeIndex was moved from one year to another. The expected middle value was one third. A later pandas proposal identified conversion to float64 in `np.interp`. In October 2026, pandas merged jbrockmendel's change to shift large same-sign integer coordinates toward zero before interpolation. That change is in pandas. The periodic closing segment and widely separated knot clusters tested here still failed in the current NumPy build. [2020 report](https://github.com/pandas-dev/pandas/issues/34601) · [Earlier proposal](https://github.com/pandas-dev/pandas/pull/64800) · [Merged pandas fix](https://github.com/pandas-dev/pandas/pull/70989) · [Related registry screening](../../../../screening/pandas-temporal-interpolation/README.md)

The December 4, 2026 follow-up added eight issue and pull-request searches across NumPy, pandas and SciPy to the original review of NumPy's feature history, tracker, commits and release notes. The reviewed material contained no earlier NumPy fix for choosing neighbors on a wide periodic integer grid. The downstream authors' priority on integer timestamp interpolation is clear. [Additional searches and upstream status](evidence/upstream.json) · [Original search and release-note record](../evidence/prior-art.json)
