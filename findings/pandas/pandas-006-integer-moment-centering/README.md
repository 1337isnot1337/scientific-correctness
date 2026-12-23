# pandas erases small spreads in large integer coordinates and nanosecond timestamps

Verified on December 4, 2026 (America/Chicago) at pandas main [6a5ad6da25e7](https://github.com/pandas-dev/pandas/commit/6a5ad6da25e7e16bc928db2102b9c5a2bae21275). The test wheel was built from that commit with Python 3.12.3 and NumPy 2.5.5. [Source verification](evidence/source-check.txt)

The report covers direct Series and DataFrame reductions with NumPy-backed data, including pandas nullable integers. [Series.std documentation](https://pandas.pydata.org/docs/dev/reference/api/pandas.Series.std.html) · [Series.var documentation](https://pandas.pydata.org/docs/dev/reference/api/pandas.Series.var.html)

## Reproduction and reference

Run `python reproduce.py`. Take two observations four nanoseconds before and after midnight on January 1, 2026. Their mean is midnight, so both squared deviations are 16 square nanoseconds. The population standard deviation is exactly 4 ns. Pandas returns 0 ns for timezone-naive timestamps, UTC timestamps, and the same integers interpreted as timedelta ticks. A `NaT` placed between the two observations is omitted.

Adding a common offset to `[1, 1, 2, 6, 10]` must preserve all central moments. The script calculates the mean and the second through fourth central moments with Python integers and exact fractions. It applies the sample skewness and Fisher excess kurtosis corrections used by pandas.

| Statistic | Main on int64 values with offset 2⁶² | Expected |
| --- | ---: | ---: |
| Population variance | 0 | 12.4 |
| Population standard deviation | 0 | 3.521363372331802 |
| Standard error with `ddof=0` | 0 | 1.574801574802362 |
| Adjusted skewness | NaN | 1.106130138388756 |
| Adjusted excess kurtosis | NaN | −0.247658688865765 |

The integer error occurs for signed and unsigned 64-bit data, with or without nullable masks. [Main output](evidence/repro-head.txt) · [Patched output](evidence/repro-patched.txt)

## Cause and patch

The reductions cast the absolute integer coordinates to float64 before taking differences. Around midnight in the example, the spacing between adjacent float64 values is 256 nanoseconds. The two observed timestamps therefore become identical. In the nullable variant, NumPy's variance path receives the uncentered integer buffer. The loss occurs before either moment algorithm can compensate for it. [Current pandas implementation](https://github.com/pandas-dev/pandas/blob/6a5ad6da25e7e16bc928db2102b9c5a2bae21275/pandas/core/nanops.py#L1297-L1375) · [Nullable reduction path](https://github.com/pandas-dev/pandas/blob/6a5ad6da25e7e16bc928db2102b9c5a2bae21275/pandas/core/array_algos/masked_reductions.py#L222-L259)

The [draft patch](fix.patch) subtracts the smallest valid sample in each slice in integer arithmetic before converting to float64. Differences are nonnegative and can span the full unsigned 64-bit range. Subtracting the bit patterns in uint64 gives the exact difference even across the signed range. Each existing kernel then uses those differences with the original mask and degrees of freedom. A range check skips the temporary when the original values fall within the consecutive-integer range of float64. The integer variance and standard deviation paths use pandas' kernel so optional Bottleneck dispatch cannot bypass the correction.

All 33 new cases failed before the draft and passed afterwards. The reductions, nanops, and nullable integer suites recorded 4,391 passes and 68 skips. The standalone checker passed 196 comparisons with exact integer references across both Bottleneck settings, the signed and unsigned limits, and both DataFrame axes. [Baseline regressions](evidence/test-head.txt) · [Patched suites](evidence/test-patched.txt) · [Test commands](evidence/commands.md) · [Reference checker](check_reference.py) · [Reference results](evidence/reference-check.txt)

An isolated timing run on one million ordinary int64 samples measured 2.25 ms on the baseline and 3.13 ms with the draft with Bottleneck enabled. With a large offset, the draft took 4.79 ms on the same sample size. The recorded timings include the extra range checks and, where needed, the integer translation. [Timing script](benchmark.py) · [Timing output](evidence/benchmark.txt)

## Upstream status

The December 4 search covered issues, pull requests, indexed comments, release notes, and relevant source history. Issue #51332 discusses loss from converting integer data in grouped standard deviation. PR #64848 introduced the current central-moment kernel for direct variance. PR #70945 addresses a separate float32 precision failure with Bottleneck. The search found no earlier reproduction or patch for the direct integer and timestamp reductions reported here. [Tracker evidence](evidence/upstream-check.txt) · [GroupBy discussion](https://github.com/pandas-dev/pandas/issues/51332) · [Direct variance refactor](https://github.com/pandas-dev/pandas/pull/64848) · [Bottleneck change](https://github.com/pandas-dev/pandas/pull/70945)

## Registry review

An independent review on December 23, 2026 confirmed the finding. [Review record](../../../archive/review-2026-12-23/README.md) · [Review #78](https://github.com/1337isnot1337/scientific-correctness/issues/78)
