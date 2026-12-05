# pandas audit on main

The checkout is pinned to `4e25e60b8bf6b16f6c871a757c8b6d55f54f8629`.
The local wheel build and command output are in [build.log](build.log).
[Upstream commit](https://github.com/pandas-dev/pandas/commit/4e25e60b8bf6b16f6c871a757c8b6d55f54f8629)

## Time-based exponentially weighted mean

`_calculate_deltas` converts absolute timestamps to floats before
subtracting them. At a modern Unix epoch timestamp, binary64 spacing
is larger than a one-nanosecond observation interval. The same helper
converts the half-life to an integer number of timestamp units, which
can truncate a finer half-life to zero. Run the exact-reference
[reproducer](../reproduce.py) after installing the main wheel. The
two draft regressions, int64-span control, and implementation are in
the `.pandas-ewm-worktree` checkout. Both cases reproduced in the
compiled main wheel. [Verified report](../README.md)

The prior art search returned reports about window
definitions, missing values, and the original support for non-nanosecond
timestamp arrays. The original non-nanosecond change added the integer
unit conversion. No matching report about either precision symptom
was found in the GitHub queries so far.
[Search log](ewm-prior-art.txt) · [Non-nanosecond input support](https://github.com/pandas-dev/pandas/pull/56262) · [Missing-value semantics](https://github.com/pandas-dev/pandas/issues/66523)

## Weighted rolling variance

Pandas issue #54333 already reports that rolling weighted variance
rotates the weight kernel as the window advances. Draft PRs #55153
and #70252 proposed fixes and were closed. This is known upstream.
[Issue](https://github.com/pandas-dev/pandas/issues/54333) · [PR #55153](https://github.com/pandas-dev/pandas/pull/55153) · [PR #70252](https://github.com/pandas-dev/pandas/pull/70252) · [Search log](rolling-weighted-variance-prior-art.txt)

On December 4, 2026, a boxcar window of width three on observations 1 and 3 returned sample variance 1.5 in pandas 3.1.2 and development revision `6a5ad6d`. The exact sample variance is 2. An intervening missing observation gives the same discrepancy. In September 2026 lucaluo925 identified the same two-of-three discrepancy in the upstream discussion and tested the observation-count correction in PR #70252. This screening result belongs to that prior work. [September report](https://github.com/pandas-dev/pandas/issues/54333#issuecomment-5821319059) · [Earlier patch](https://github.com/pandas-dev/pandas/pull/70252/files) · [Reproducer](../../pandas-005-weighted-window-endpoints/evidence/known-variance.py) · [Recorded values](../../pandas-005-weighted-window-endpoints/evidence/known-variance.txt)
