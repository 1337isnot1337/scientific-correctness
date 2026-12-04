# SciPy chatterjeexi creates ties when converting large integers

Verified on current SciPy main
`80a1a3efe377e0f0e68d247353b0cb80f49e3c0f`, built as
`2.0.0.dev0+git20261203.80a1a3e`.
[Default-branch check](evidence/current-main.tsv)

[reproduce.py](reproduce.py) uses four distinct integer timestamps
with measurements that increase in timestamp order. The ordered
measurement ranks are `[1, 2, 3, 4]`. The absolute differences
sum to 3, giving ξ = 0.4. Among the 24 permutations of the four
measurements, only the increasing and decreasing orders attain
that statistic. The exact one-sided p-value is `2 / 24`.

| Result | Unpatched main | Patched main | Analytic reference |
| --- | ---: | ---: | ---: |
| Chatterjee ξ | 0 | 0.4 | 0.4 |
| Exact permutation p-value | 0.75 | 0.08333333333333333 | 2 / 24 |

The unpatched function gives the expected result when the same
timestamps are expressed as integer offsets from the epoch value
in the example. [Unpatched output](evidence/main-before-output.txt) · [Patched output](evidence/main-after-output.txt)

## Root cause and fix

`chatterjeexi` converts both inputs to floating point before
ordering or ranking. The example's four timestamps become two
distinct values. This happens even when both input arrays have
the same integer dtype. For mixed dtypes, the shared axis and NaN
wrapper can also cause the conversion. [Pinned implementation](https://github.com/scipy/scipy/blob/80a1a3efe377e0f0e68d247353b0cb80f49e3c0f/scipy/stats/_correlation.py#L214-L248)

[fix.patch](fix.patch) keeps the input values in dtypes that preserve
their order through ranking and converts the ranks for the subsequent
arithmetic. It computes the count of values greater than or equal to
each observation from the minimum rank, which avoids negating unsigned
integers or the smallest signed integer. The regression tests place
the large integers in either input and pair them with integer or
floating-point measurements.

The four new NumPy cases failed before the patch. The patched
correlation suite passed 133 tests on NumPy and Array API Strict.
[Failing regressions](evidence/main-before-test.txt) · [Patched suite](evidence/correlation-suite.txt)

## Prior art

SciPy issue #23355 reported different ξ values across NumPy
versions for inputs containing actual ties. The ensuing PR documented
how to handle those ties. The four integers in this audit are already
distinct when the user passes them to SciPy. I found no exact public
report or fix for false ties from pre-ranking floating-point
conversion in the SciPy tracker, cross-repository searches, or
the related introduction and Array API PRs.
[Search log](evidence/search-github.txt) · [Genuine-tie issue](https://github.com/scipy/scipy/issues/23355) · [Documentation PR](https://github.com/scipy/scipy/pull/23427) · [Array API PR](https://github.com/scipy/scipy/pull/23849)

The local patch applies directly to the pinned commit and includes
the shared axis-wrapper change used by the
[Spearman patch](../scipy-002-spearman-mixed-dtypes/fix.patch). Apply those shared
hunks once when combining the two drafts. The combined correlation
suite reported 139 passes and 64 skips. [Combined suite](evidence/combined-correlation-test.txt)

Nothing was submitted upstream.

[Review SCIPY-003](https://github.com/1337isnot1337/scientific-correctness/issues?q=is%3Aissue+SCIPY-003+in%3Atitle) · [Default-branch comparison](../../../prior-art/default-branches.md#scipy-003)
