# Astropy downsampling can truncate means and wrap sums

Reproduced on Astropy's current default branch [7957d101088c](https://github.com/astropy/astropy/commit/7957d101088c623e6dc6e5d64c698176b211b2b2), checked December 3, 2026 (America/Chicago). The official development wheel was Astropy 9.0.0.dev54+g7957d1010. Its downsampling module matched the checked-out source byte for byte. [Source verification](evidence/source-check.txt)

## Reproduction

Run `python reproduce.py`. Three observations lie inside the first and third bins of a three-bin series. The first bin has two observations and the middle bin is empty. The reference computes the sum or mean from the original values with Python integers. The documented default reducer is a NaN-aware mean. [API reference](https://docs.astropy.org/en/latest/api/astropy.timeseries.aggregate_downsample.html)

| Input and reduction | Expected | Current main | Patched |
| --- | --- | --- | --- |
| `int8` column, mean of 100 and 101 | 100.5 | 100 | 100.5 |
| `int8` column, sum of 100 and 101 | 201 | −55 | 201 |
| Integer count quantity, mean of 100 and 101 | 100.5 ct | Precision-loss `TypeError` | 100.5 ct |
| Integer count quantity, sum of 2⁵³ and 1 | 9,007,199,254,740,993 ct | 9,007,199,254,740,992 ct | 9,007,199,254,740,993 ct |
| Empty bin in the integer quantity sum | Masked | −9,223,372,036,854,775,808 ct | Masked |

[Standalone reproduction](reproduce.py) · [Current output](evidence/repro-head.txt) · [Patched output](evidence/repro-patched.txt)

## Cause and patch

The reducer returns a floating-point mean or a widened sum, but the destination is allocated with the source column's dtype. The assignment truncates a fractional mean or wraps a widened sum. On the unit-bearing path, constructing a quantity from the result can also coerce an exact integer to float, and placing a NaN sentinel into the integer destination produces an apparent measurement for an empty bin. [Current code](https://github.com/astropy/astropy/blob/7957d101088c623e6dc6e5d64c698176b211b2b2/astropy/timeseries/downsample.py#L317-L357)

[fix.patch](fix.patch) allocates the destination using the reduction result's dtype and retains the unit. Empty quantity bins use NaN for ordinary floating-point outputs and a mask for integer outputs. Six existing assertions were updated where they encoded truncated means. The corrected expectations were cross-checked with floating-point input on unmodified main using the same timestamps and bin definitions. [Control outputs](evidence/float-controls.txt)

All five new cases failed on current main. With the patch, all 41 downsampling tests passed. The full time-series suite recorded 2,878 passes and 6 skips. Applying both Astropy patches together yielded 43 passing downsampling tests. [Regression failures](evidence/test-head.txt) · [Patched tests](evidence/test-patched.txt) · [Time-series suite](evidence/test-timeseries-patched.txt) · [Combined downsampling tests](evidence/test-combined-downsample.txt)

## Upstream status

Searches covered open and closed issues, PRs, indexed comments, public web results, and the current changelog. No match turned up for one-dimensional downsampling that truncates or wraps the reduction result. PR #13126 proposed a faster reduction for ndarray columns and retained the source dtype. Open PR #20286 addresses a separate multidimensional bug and its proposed allocation also uses the source dtype. [Search record](evidence/upstream-check.txt) · [PR #13126](https://github.com/astropy/astropy/pull/13126) · [PR #20286](https://github.com/astropy/astropy/pull/20286)

## Registry review

An independent review on December 23, 2026 confirmed the finding. [Review record](../../../archive/review-2026-12-23/README.md) · [Review #50](https://github.com/1337isnot1337/scientific-correctness/issues/50)
