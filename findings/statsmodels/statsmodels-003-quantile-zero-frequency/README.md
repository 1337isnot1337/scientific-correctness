# statsmodels weighted quantiles count observations with zero frequency

Verified against current main [64d1362e2ddc](https://github.com/statsmodels/statsmodels/commit/64d1362e2ddc1519d11aad0eb9f17fb6fd00d677) on December 3, 2026 (America/Chicago). The runs used the exact main-branch `statsmodels.stats.weightstats` module and current test module over the development wheel 0.15.1.dev1893+g39a9456e5. [Source verification](evidence/source-check.txt) · [Current implementation](https://github.com/statsmodels/statsmodels/blob/64d1362e2ddc1519d11aad0eb9f17fb6fd00d677/statsmodels/stats/weightstats.py)

## Reproduction and reference

A frequency table can include rows for all possible levels, even when some have zero observations. Use values `[1.0, 10.0, 20.0, 30.0, 100.0]` and frequencies `[0, 2, 0, 2, 0]`. Both literal replication and the documented `asrepeats()` method give `[10.0, 10.0, 30.0, 30.0]`. NumPy's averaged inverse CDF on this expanded sample gives 20 as its median, and the endpoints are its minimum and maximum, 10 and 30. [Case-weight definition](https://www.statsmodels.org/dev/generated/statsmodels.stats.weightstats.DescrStatsW.html) · [Weighted quantile definition](https://www.statsmodels.org/dev/generated/statsmodels.stats.weightstats.DescrStatsW.quantile.html)

| Probability | Expected | Current main | Patched |
| --- | ---: | ---: | ---: |
| 0 | 10 | 5.5 | 10 |
| 0.25 | 10 | 10 | 10 |
| 0.5 | 20 | 15 | 20 |
| 0.75 | 30 | 30 | 30 |
| 1 | 30 | 65 | 30 |

Run `python reproduce.py` with the implementation under test. This also reproduces the case in which a variable's only nonmissing values have zero weight. Main reports 10 as its median, although the effective sample is empty. The proposed behavior is to return NaN for that variable.

## Cause and patch

`_quantile()` groups every observed value into the cumulative-weight table. A zero-weight value introduces a row with the same cumulative weight as its predecessor. At an exact cumulative boundary the midpoint calculation then uses the next row, even when that row adds zero mass. A leading zero-weight row can also be selected for the minimum.

[fix.patch](fix.patch) filters zero weights before grouping and returns NaNs if there are no nonmissing positive-weight observations for a variable. The two new regression tests fail on main. All 106 weightstats tests pass with the patch, as does the repository-wide Ruff lint check. An additional 1,000 generated frequency tables covering 10,000 quantile results matched NumPy on the explicitly replicated samples. [Additional replay](check_frequency_tables.py) · [Replay output](evidence/frequency-table-check.txt)

## Upstream status

I searched public issues and PRs in all states, including indexed comments, and checked development release notes and nearby diffs. Issue #8667 covers sensitivity to floating-point probability inputs. PR #11401 fixed truncation of fractional midpoints for integer-valued data, and open PR #11453 preserves pandas labels. The earlier weight-validation PR explicitly retained zero as a valid case weight and tested an interior quantile for a separate configuration. I found no matching report or fix for the zero-weight rows entering the quantile calculation. [Probability-rounding issue #8667](https://github.com/statsmodels/statsmodels/issues/8667) · [Integer-midpoint fix #11401](https://github.com/statsmodels/statsmodels/pull/11401) · [Pandas-label PR #11453](https://github.com/statsmodels/statsmodels/pull/11453) · [Weight-validation PR #10355](https://github.com/statsmodels/statsmodels/pull/10355)

Recorded evidence is in [repro-head.txt](evidence/repro-head.txt), [repro-patched.txt](evidence/repro-patched.txt), [test-head.txt](evidence/test-head.txt), [test-patched.txt](evidence/test-patched.txt), [lint.txt](evidence/lint.txt), and [upstream-check.txt](evidence/upstream-check.txt). The patch and evidence are local.

## Registry review

An independent review on December 23, 2026 confirmed the finding. nikolas-sapa opened statsmodels PR #11558 on December 8, which drops rows with zero weight. It is still open, and gave the same results as [this draft](fix.patch) in the independent check. [Upstream PR](https://github.com/statsmodels/statsmodels/pull/11558) · [Review record](../../../archive/review-2026-12-23/README.md#upstream-reports-since-december-3) · [Review #55](https://github.com/1337isnot1337/scientific-correctness/issues/55)
