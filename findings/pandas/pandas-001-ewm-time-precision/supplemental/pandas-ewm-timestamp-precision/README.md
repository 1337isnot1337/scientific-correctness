# pandas EWM loses short intervals between modern timestamps

Verified on the current default branch at [4e25e60b8bf6](https://github.com/pandas-dev/pandas/commit/4e25e60b8bf6b16f6c871a757c8b6d55f54f8629) on December 3, 2026 (America/Chicago). The local run uses the full current `ewm.py` and public `NDFrame.ewm()` module over the development wheel 3.2.0.dev0+814.g2e82c4e. The Cython window and timedelta modules have no source differences between that wheel's commit and current main. [Source verification](evidence/source-check.txt) · [EWM implementation](https://github.com/pandas-dev/pandas/blob/4e25e60b8bf6b16f6c871a757c8b6d55f54f8629/pandas/core/window/ewm.py)

## Reproduction and analytic reference

Run `python reproduce.py` with the current development implementation. The values are `[0.0, 1.0]`, observed at midnight on 2026-01-01 and one nanosecond later, with a one-nanosecond half-life. The first observation must have half its original weight after exactly one half-life. The adjusted mean is therefore `1 / (1 + 0.5) = 2/3`. The recursive form with `adjust=False` combines the two values with weights 1/2 each.

| Timestamp case | adjust | Expected | Current main | Patched |
| --- | --- | ---: | ---: | ---: |
| One nanosecond apart in 2026 | True | 0.6666666666666666 | 0.5 | 0.6666666666666666 |
| One nanosecond apart in 2026 | False | 0.5 | 0 | 0.5 |
| One nanosecond apart at the Unix epoch | True | 0.6666666666666666 | 0.6666666666666666 | 0.6666666666666666 |
| One nanosecond apart at the Unix epoch | False | 0.5 | 0.5 | 0.5 |

Moving the same data from the epoch to 2026 changes the computed mean without changing either interval or values. The control with two half-lives spanning more than the signed int64 range gives the expected 0.8 and 0.75 with both implementations.

## Cause and patch

`_calculate_deltas()` converts the absolute timestamp ticks to float64 and then takes differences. The float64 spacing near the 2026 epoch offset is 256 nanoseconds. The two ticks in the example round to the same value, yielding a zero interval instead of one half-life.

[fix.patch](fix.patch) calculates the timestamp difference in integer units, converts the resulting magnitude to float64, and then divides by the half-life. Unsigned arithmetic allows differences larger than the signed int64 range. The order of the timestamp pair determines the sign.

The new one-nanosecond regression failed on current main in all 28 combinations of time zone and adjustment mode. The patched EWM and groupby window suites recorded 455 passes and 28 skips. The additional wide-interval tests also passed, and the patched helper agreed with an exact Python-integer calculation on [6,075 signed interval cases](evidence/signed-deltas-check.txt). [Signed-interval replay](check_signed_deltas.py) · [Ruff check](evidence/lint.txt)

## Prior art

Issue #66523 covers missing observations and the rules for updating the recursive weight. The current example has two finite observations and affects both adjustment modes before that logic runs. PR #56262 addressed timestamp units, and PR #70989 addressed the analogous float64 precision loss in interpolation. The tracker, comments, development release notes, and external searches did not surface a report or fix for the EWM timestamp subtraction. [Missing observations #66523](https://github.com/pandas-dev/pandas/issues/66523) · [Non-nanosecond units #56262](https://github.com/pandas-dev/pandas/pull/56262) · [Interpolation #70989](https://github.com/pandas-dev/pandas/pull/70989)

Captured results are in [repro-head.txt](evidence/repro-head.txt), [repro-patched.txt](evidence/repro-patched.txt), [test-head.txt](evidence/test-head.txt), [test-patched.txt](evidence/test-patched.txt), and [upstream-check.txt](evidence/upstream-check.txt). The patch and evidence are local.

## Registry review

This study accompanies [the existing registry case](../../README.md). [Review #16](https://github.com/1337isnot1337/scientific-correctness/issues/16)
