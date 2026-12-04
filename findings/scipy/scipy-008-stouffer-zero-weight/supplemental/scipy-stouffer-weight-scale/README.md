# SciPy weighted Stouffer p-values depend on the common weight scale

Verified on current SciPy main [fcf6e75c2f0e](https://github.com/scipy/scipy/commit/fcf6e75c2f0e5ca45b2729184587a55bf355c9a4), checked December 4, 2026 (America/Chicago). The development wheel reports `2.0.0.dev0+git20261201.9542bb9`. Its `_stats_py.py` matches current main byte for byte. The test overlay uses current main's Array API helper. [Source verification](evidence/source-check.txt)

## Reproduction

Run `python reproduce.py`. With independent p-values 0.01 and 0.05 and weights 1 and 2, the weighted Stouffer statistic is the weighted sum of normal inverse survival scores divided by the Euclidean norm of the weights. The same positive factor cancels from both. The script evaluates the reference with Python's `statistics.NormalDist`, `math.hypot`, and `math.erfc`. Powers of two preserve the 1:2 weight ratio exactly. [SciPy API reference](https://docs.scipy.org/doc/scipy/reference/generated/scipy.stats.combine_pvalues.html)

| Case | Current main | Expected and patched |
| --- | --- | --- |
| Weights `[1, 2] * 2**600` | Z = 0, p = 0.5 | Z ≈ 2.51158, p ≈ 0.00600967 |
| Weights `[1, 2] * 2**-600` | Z = +∞, p = 0 | Z ≈ 2.51158, p ≈ 0.00600967 |
| p-values `[0, 0.05, 1]`, weights `[0, 1, 0]` | Z = NaN, p = NaN | Z ≈ 1.64485, p ≈ 0.05 |

In the last case, the middle study carries all of the weight. The script also exercises much larger weights and the smallest positive binary64 weight. [Current output](evidence/repro-head.txt) · [Patched output](evidence/repro-patched.txt)

## Cause and patch

The current implementation forms the dot product and weight norm directly. Squaring large weights overflows in the norm. Squaring small weights underflows to zero. At p = 0 or 1, a zero-weight observation also produces the indeterminate product `0 * Inf`, which propagates to the result. [Current code](https://github.com/scipy/scipy/blob/fcf6e75c2f0e5ca45b2729184587a55bf355c9a4/scipy/stats/_stats_py.py#L9097-L9108)

[fix.patch](fix.patch) divides weights by the maximum absolute weight in each reduction slice before computing the dot product and norm. It discards infinite scores at exact zero weights. For a nonzero weight and an infinite score, it uses the weight's sign so that an endpoint is preserved even when the rescaled weight rounds to zero.

Six new cases failed on current main and four endpoint controls passed. All 94 Stouffer and other `combine_pvalues` tests passed with the patch. The broader stats test module recorded 2,322 passes, 84 skips, and six expected failures. All 49 selected axis and NaN-policy tests passed. Independent checks compared 184 results across NumPy and Array API Strict against the standard-library formula, plus three checks for NaN omission and masks. [Baseline](evidence/test-head.txt) · [Patched method tests](evidence/test-patched.txt) · [Broader suite](evidence/test-stats-patched.txt) · [Axis and NaN tests](evidence/test-axis-nan-policy-patched.txt) · [Independent checks](evidence/reference-check.txt)

A single-host NumPy timing with 100,000 weighted p-values increased from 2.06 to 3.17 ms per call. [Timing sample](evidence/timing-sample.txt)

## Upstream status

Searches covered open and closed issues, PRs, indexed comments, public web results, and the development and historical changelogs. I found no matching public report or fix for the weight-scale failure or for a Stouffer endpoint given zero weight. The original PR's underflow discussion concerns Fisher's chi-square calculation. Issue #8506 discusses an endpoint that carries nonzero weight. [Search record](evidence/upstream-check.txt) · [Original PR #3109](https://github.com/scipy/scipy/pull/3109) · [Endpoint issue #8506](https://github.com/scipy/scipy/issues/8506)

The local patch and regression tests were drafted with AI assistance. Human review is pending.

## Registry review

This study accompanies [the existing registry case](../../README.md). [Review #30](https://github.com/1337isnot1337/scientific-correctness/issues/30)
