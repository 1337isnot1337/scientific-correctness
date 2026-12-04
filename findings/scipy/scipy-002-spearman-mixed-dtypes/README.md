# SciPy spearmanrho loses the order of mixed-dtype observations

Verified on current SciPy main
`80a1a3efe377e0f0e68d247353b0cb80f49e3c0f`, built as
`2.0.0.dev0+git20261203.80a1a3e`.
[Default-branch check](evidence/current-main.tsv)

[reproduce.py](reproduce.py) passes four distinct integer epoch
timestamps and four increasing floating-point measurements.
Both rank sequences are exactly `[1, 2, 3, 4]`, so Spearman's
rho is exactly 1. The exact two-sided permutation p-value is
`2 / 24` because only the matching and reversed order reach
`|rho| = 1` among the 24 permutations.

| Result | Unpatched main | Patched main | Analytic reference |
| --- | ---: | ---: | ---: |
| Spearman rho | 0.7745966692414834 | 1 | 1 |
| Exact two-sided p-value | 0.5 | 0.08333333333333333 | 2 / 24 |

Subtracting the first timestamp in integer arithmetic gives the
expected rho of 1 on unpatched main as well.
[Unpatched output](evidence/main-before-output.txt) · [Patched output](evidence/main-after-output.txt) · [SciPy development documentation](https://scipy.github.io/devdocs/reference/generated/scipy.stats.spearmanrho.html)

The axis and NaN wrapper promotes the two samples to a common
dtype before ranking. The cast to float64 collapses distinct
integer timestamps to equal values. The ranking code sorts each
sample separately once it receives the inputs. Current
`spearmanr` has a similar conversion when it stacks two inputs.
[Wrapper source](https://github.com/scipy/scipy/blob/80a1a3efe377e0f0e68d247353b0cb80f49e3c0f/scipy/stats/_axis_nan_policy.py#L525-L531) · [spearmanrho source](https://github.com/scipy/scipy/blob/80a1a3efe377e0f0e68d247353b0cb80f49e3c0f/scipy/stats/_correlation.py#L383-L387)

[fix.patch](fix.patch) lets `spearmanrho` preserve per-sample
dtypes when joint promotion could create false ties. It reads
mixed-dtype batch slices from their original arrays and chooses
per-sample sentinels for legacy NumPy masks. For MArray, the ranking
code uses dense ranks as order-preserving keys before inserting NaNs,
so that step cannot round distinct input timestamps together.

The four regression cases failed on the original NumPy-backed build
and passed with the patch. The regression covers 1-D data, broadcast
batches, paired NaN omission, and masked inputs. The final NumPy
correlation, ranking, and axis/NaN-policy suites reported 2,467 passed
and 29 skipped. The `spearmanrho` tests on NumPy and Array API Strict
reported 55 passed. The selected MArray suite reported 98 passed,
including the new mixed-dtype test on both backends.
[Failing regressions](evidence/main-before-test.txt) · [Patched regressions](evidence/main-after-test.txt) · [NumPy suites](evidence/numpy-final-suite.txt) · [Array API suite](evidence/array-api-test.txt) · [MArray suite](evidence/marray-test.txt) · [Exact MArray rank and tie-count check](evidence/marray-mixed-output.txt)

## Prior art

I checked the `spearmanrho` and axis-wrapper introduction PRs,
current release notes, the SciPy tracker, cross-repository GitHub
issues and PRs, and web searches. I found no separate public report
or patch for false ties from mixed-dtype promotion in
`spearmanrho` in the sources searched.
[Search results](evidence/search-github.txt) · [MArray ranking search](evidence/search-rankdata.txt) · [Function PR](https://github.com/scipy/scipy/pull/23851) · [Array API wrapper PR](https://github.com/scipy/scipy/pull/22857)

The patch applies at the pinned commit. The local edits are in
`.scipy-spearman-worktree`. Nothing was submitted upstream.

[Review SCIPY-002](https://github.com/1337isnot1337/scientific-correctness/issues?q=is%3Aissue+SCIPY-002+in%3Atitle) · [Default-branch comparison](../../../prior-art/default-branches.md#scipy-002)
