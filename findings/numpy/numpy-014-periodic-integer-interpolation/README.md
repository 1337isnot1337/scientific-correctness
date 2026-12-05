# Periodic interpolation loses the phase of large integer timestamps

NumPy 2.5.5 and development commit `c8fa8d8` return the first sample four times when asked to interpolate four consecutive integer ticks with period 4. The query positions are distinct int64 values. The knots, sample values, and period can all be small binary64 values. [Tested development revision](https://github.com/numpy/numpy/commit/c8fa8d8b9a58d4286e5d6d8865da6011c46d45cf) · [Registry review](https://github.com/1337isnot1337/scientific-correctness/issues/77)

```python
import numpy as np

ticks = 10**18 + np.arange(4, dtype=np.int64)
curve = np.interp(ticks, [0., 1., 2., 3.], [0., 1., 2., 3.], period=4.)
print(curve)  # [0. 0. 0. 0.]
```

Since 10¹⁸ is divisible by 4, the queries fall exactly on knots 0, 1, 2 and 3 in that order. The expected values are **[0, 1, 2, 3]**. NumPy documents periodic normalization before sorting the knots. It accepts an array-like query and returns the piecewise linear interpolant at that query. [NumPy interpolation documentation](https://numpy.org/doc/stable/reference/generated/numpy.interp.html)

| Input | Expected | Release and unmodified development | Draft patch |
| --- | --- | --- | --- |
| Four queries starting at 10¹⁸, period 4 | [0, 1, 2, 3] | [0, 0, 0, 0] | [0, 1, 2, 3] |
| Same translation applied only to integer knots | [0, 1, 2, 3] | [3, 2.25, 1.5, 0.75] | [0, 1, 2, 3] |
| Consecutive integer queries, period 2.5 | [0, 2, 4, 1, 3] | [0, 0, 0, 0, 0] | [0, 2, 4, 1, 3] |
| 64 ns steps on a ramp in a one-second cycle | [0, 0.25, 0.5, 0.75, 1] | [0, 0, 0, 1, 1] | [0, 0.25, 0.5, 0.75, 1] |

The last example stores nanoseconds since the Unix epoch. Its response rises linearly from 0 at the start of the second to 1 at 256 ns. The reference program reduces each input with rational arithmetic, identifies the neighboring knots, and calculates their linear combination. [Runnable examples](reproduce.py) · [Release output](evidence/release.txt) · [Development output](evidence/baseline.txt) · [Patched output](evidence/patched.txt)

For integer nanoseconds and a one-second period, a workaround on the tested versions is to compute `phase = ticks % 1_000_000_000` while the timestamps still have integer dtype, then pass `phase` to `np.interp`. Apply the same reduction to the sample knots if they also contain epoch timestamps. The phases for this period fit exactly in binary64.

## Cause and proposed change

The periodic branch converts both coordinates to binary64 before taking the remainder. At 10¹⁸ consecutive binary64 values are 128 ticks apart. The conversion maps all four queries to one number, and the modulo operation then gives them the same phase. Moving only the knots instead gives the interpolator four coincident sample positions. [Source at the tested revision](https://github.com/numpy/numpy/blob/c8fa8d8b9a58d4286e5d6d8865da6011c46d45cf/numpy/lib/_function_base_impl.py#L1673-L1697)

The patch reduces native signed or unsigned integer coordinates before converting to binary64. For a fractional period with exact binary representation `p/q`, it first reduces each integer modulo `p`. Subtracting a multiple of `p` removes a whole number of periods. For a nonintegral binary64 period, `p` has at most 53 bits, so that smaller integer is exactly representable for the final remainder operation. Integral periods use a single integer remainder. Moduli beyond the native integer range use Python integers. [Patch and regression tests](fix.patch)

The same branch takes the absolute value of the supplied period. For `np.int8(-128)`, the absolute value overflows in int8. On six ordinary floating query positions the old code warns and returns six ones. Converting the scalar period before taking its magnitude recovers [0, 0.5, 1, 2, 3, 1.5]. [Recorded outputs](evidence/baseline.txt) · [Patched outputs](evidence/patched.txt)

**Remaining boundary.** If the true phases themselves are too large to distinguish in binary64, the interpolation kernel can still merge neighboring knots. With `period=2*10**18` and both the observations and queries at `10**18 + [0, 1, 2, 3]`, the expected knot values are [0, 1, 2, 3]. Both the original and the patched build give [3, 3, 3, 3]. The smaller-period cases above lose information before phase reduction. This larger-period case loses it afterward. [Boundary example](reproduce.py) · [Patched result](evidence/patched.txt)

### Follow-up on large periods

A subsequent draft recovers distinct large phases, including exact knots, midpoints, and interpolation across the end of a cycle. It also fixes a last-knot regression in the first patch. The follow-up documents the earlier pandas timestamp report and merged correction, and measures the additional cost of the general periodic calculation. [Wide-period investigation and combined patch](wide-period/README.md)

## Verification

All eight new regressions failed on the unmodified development build and passed after applying the saved patch in a fresh checkout. The patched NumPy library test directory recorded 5,091 passes, 193 skips, three expected failures and one unexpected pass. That last test, an object-array padding case, also passed unexpectedly on the unmodified build. Both runs used the same compiled NumPy extensions. [Test results](evidence/tests.txt) · [Development runtime](evidence/baseline-runtime.txt) · [Patched runtime](evidence/patched-runtime.txt) · [Replay instructions](evidence/commands.md)

An independent check compared 24,426 integer phases with correctly rounded rational remainders and 4,412 public interpolation outputs with rationally calculated expectations. It covered signed and unsigned integer limits, different byte orders, fractional and negative periods, unsorted knots, complex sample values, multidimensional queries and a wrapped segment. Another 189 comparisons matched the unmodified build for returned values, output shapes and dtypes, warnings and exceptions on the selected compatibility inputs. [Reference program](verify.py) · [Reference results](evidence/reference.txt) · [Compatibility inputs](evidence/compatibility.py) · [Compatibility results](evidence/compatibility.txt)

In one CPU timing run with 100,000 large-integer queries, median call times were 2.39 ms before and 1.29 ms after for period 360, and 2.48 ms before and 4.16 ms after for period 2.5. [Timing script](evidence/timing.py) · [Measured outputs](evidence/timing.txt)

## Upstream status and prior work

Saullo Castro introduced periodic interpolation in PR 5117. The merged code already converted coordinates to binary64 before reduction. Its discussion covers normalization and the periodic boundary. Holt59 later reported platform-dependent results for periodic knots defined with expressions such as `135 - eps`. On binary64 that expression already equals 135 before NumPy receives it. Our first example supplies four ordinary, exactly distinct floating knots and varies only the integer queries. [Original feature and review](https://github.com/numpy/numpy/pull/5117) · [NumPy 1.10 release notes](https://github.com/numpy/numpy/blob/c8fa8d8b9a58d4286e5d6d8865da6011c46d45cf/doc/source/release/1.10.0-notes.rst) · [Periodic-knot report](https://github.com/numpy/numpy/issues/24632)

A separate closed report by wrong-nebula concerns floating-point spans that overflow during interpolation. Maintainers asked for evidence of practical impact and declined that change. Saurav Singla also reported loss of integer timestamp precision in `np.gradient`, which prompted a proposal by 2Zest for coordinate differences. Those discussions are relevant prior work on the interpolation routine and on integer timestamp precision. [Floating-span report](https://github.com/numpy/numpy/issues/33584) · [Gradient timestamp report](https://github.com/numpy/numpy/issues/33173) · [Gradient proposal](https://github.com/numpy/numpy/pull/33255)

On December 4, 2026, the search covered open and closed issues and pull requests, comments, commit searches, recent source-file history, the original feature patch, release notes and web searches. The reviewed material contained no earlier report or merged correction for this exact loss of integer query phase before modulo, or for the minimum signed period in `np.interp`. Independent review is open. [Dated search record](evidence/prior-art.json)
