# statsmodels Holm corrections can reject a hypothesis whose p-value is missing

Reproduced on December 4, 2026 (America/Chicago) at statsmodels main [64d1362e2ddc](https://github.com/statsmodels/statsmodels/commit/64d1362e2ddc1519d11aad0eb9f17fb6fd00d677). The tests used statsmodels `0.16.0.dev4056+g64d1362e2` built from that exact source with Python 3.12.3 and NumPy 2.5.5. [Source verification](evidence/source-check.txt)

The development documentation says that a NaN p-value is counted as a test, its adjusted p-value stays NaN, and its hypothesis remains unrejected. [Development API documentation](https://www.statsmodels.org/devel/generated/statsmodels.stats.multitest.multipletests.html)

## Reproduction and reference

Run `python reproduce.py`. It runs one-sample t-tests on three columns of paired differences. The first and third columns vary and have small p-values. The middle column contains only zeros, so its t-test is undefined and returns NaN. Passing the result through either Holm method at alpha 0.05 gives a rejection flag of `True` for all three hypotheses.

| Method | Main rejection flags | Expected rejection flags |
| --- | --- | --- |
| Holm | `[True, True, True]` | `[True, False, True]` |
| Holm–Šidák | `[True, True, True]` | `[True, False, True]` |

The reference sorts the p-values and counts all three tests, including the missing one. For each finite value it evaluates the rank-dependent factor `m * p` for Holm or `1 - (1 - p)**m` for Holm–Šidák in Decimal, then takes the running maximum. This gives two adjusted p-values below 0.05 and leaves the undefined test unrejected. Both methods already return the expected adjusted p-values. [Main output](evidence/repro-head.txt) · [Patched output](evidence/repro-patched.txt) · [Holm and Šidák methods](https://support.sas.com/documentation/onlinedoc/stat/121/multtest.pdf#page=19)

## Cause and patch

Both methods look for the first rank whose p-value is greater than its critical value, then stop rejecting at that rank. NaN compares false with greater-than. If every finite hypothesis passes the rejection threshold, there is no stopping rank, and the missing hypothesis gets marked as rejected as well. A finite p-value that fails the threshold earlier in the ordering masks this problem. [Current implementation](https://github.com/statsmodels/statsmodels/blob/64d1362e2ddc1519d11aad0eb9f17fb6fd00d677/statsmodels/stats/multitest.py#L246-L277)

The [draft patch](fix.patch) finds the stopping rank by negating the qualifying comparison. A NaN is ineligible for rejection because it fails the less-than-or-equal check. Finite p-values keep the same critical values, and the family size still includes missing tests.

All ten new cases failed on the baseline and passed with the draft. The patched multiple-testing module recorded 597 passes. The broader stats suite recorded 5,214 passes, 11 skips, one expected failure, and 16 deselections. The checker compared 1,152 decision and adjusted-p-value arrays against Decimal references, including all-NaN families, empty inputs, several alpha levels, and each result order. [Baseline tests](evidence/test-head.txt) · [Patched multiple-testing suite](evidence/test-patched.txt) · [Test commands](evidence/commands.md) · [Reference checker](check_reference.py) · [Reference results](evidence/reference-check.txt) · [Broader suite](evidence/test-stats-patched.txt)

## Upstream status

The December 4 search covered issues, pull requests, indexed comments, and the release notes. Issue #2899 discusses NaN propagation for Benjamini–Hochberg and the convention of treating missing tests as unrejected. Issue #764 concerns finite Holm–Šidák threshold ties. PR #11128 already fixes the small-alpha threshold calculation. PR #11411 documents NaN handling, but its test has a finite nonrejection before the NaN. The search found no matching report or patch for the false rejection when every finite hypothesis is significant. [Search and history](evidence/upstream-check.txt) · [Missing p-value discussion](https://github.com/statsmodels/statsmodels/issues/2899) · [Threshold ties](https://github.com/statsmodels/statsmodels/issues/764) · [Recent validation change](https://github.com/statsmodels/statsmodels/pull/11411)

## Registry review

AI-assisted draft with independent review pending. [Review #81](https://github.com/1337isnot1337/scientific-correctness/issues/81)
