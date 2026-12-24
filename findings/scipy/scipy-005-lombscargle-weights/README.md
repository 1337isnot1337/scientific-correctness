# SciPy Lomb–Scargle overflows when normalizing finite weights

Verified against SciPy main `40960087786198b6a7a35612ab3857e32d64598f`
on 2026-12-04 UTC. The compiled runtime was
`2.0.0.dev0+git20261203.80a1a3e`, whose signal implementation matched the
current checkout byte for byte. The checkout supplied the regression tests.
[Pinned implementation](https://github.com/scipy/scipy/blob/40960087786198b6a7a35612ab3857e32d64598f/scipy/signal/_spectral_py.py#L230-L247)

## Reproduction

Run in this finding’s directory with the recorded unpatched package installed.

```sh
python reproduce.py
```

The relative weights are `[1, 0.75, 0.5, 1, 0]`. Scaling by either power
of two below leaves their ratios exact and each input finite in binary64.
Common scaling cancels in both the weighted least-squares minimization and
the ratio of residual sums of squares. A direct fit with cosine, sine,
and an intercept gives the reference powers at 0.5 and 2 rad per time unit.
[Zechmeister and Kürster, equations (3)–(5)](https://www.aanda.org/articles/aa/pdf/2009/11/aa11296-08.pdf) · [Baseline output](evidence/baseline-output.txt) · [Patched output](evidence/patched-output.txt)

| Weight multiplier | Current main | Least-squares reference | Patched |
| --- | --- | --- | --- |
| `2**-1032` | `[nan, nan]` | `[0.18366531, 0.20268214]` | `[0.18366531, 0.20268214]` |
| `1` | `[0.18366531, 0.20268214]` | `[0.18366531, 0.20268214]` | `[0.18366531, 0.20268214]` |
| `2**1023` | `[nan, nan]` | `[0.18366531, 0.20268214]` | `[0.18366531, 0.20268214]` |

## Cause and patch

`weights * (1 / weights.sum())` evaluates two unsafe intermediate quantities.
With the smallest multiplier, the reciprocal of the finite sum overflows.
With the largest multiplier, the sum itself overflows and the normalized
vector collapses to zero. The patch divides by the maximum weight first.
For finite valid weights, the resulting maximum is 1, every element is in
`[0, 1]`, and the sum is at least 1. A positive maximum also suffices to
check that nonnegative weights have a positive sum.

Both scales failed with and without a floating mean before the change.
The patched build passed all 19 Lomb–Scargle tests and all 133 spectral
tests.
[Patch](fix.patch) · [Baseline test failures](evidence/baseline-tests.txt) · [Lomb–Scargle tests](evidence/targeted-tests.txt) · [Spectral tests](evidence/spectral-tests.txt)

The weight and measurement-offset drafts touch adjacent lines, so the
combined patch reconciles their context. All 142 spectral tests passed
with both fixes in place.
[Combined patch](combined-lombscargle-fixes.patch) · [Combined tests](evidence/combined-spectral-tests.txt)

## Upstream status

The original generalized Lomb–Scargle PR #21277 introduced sample
weights. PR #21729 addresses small sine and cosine denominators in the
fit. Queries for subnormal or overflowing
weights, rescaling, and normalization found no matching report or fix
for this function. The same general scaling principle applies to the
separately verified NumPy covariance bug. Everything here remains local.
[PR #21277](https://github.com/scipy/scipy/pull/21277) · [PR #21729](https://github.com/scipy/scipy/pull/21729) · [SciPy 1.15 release notes](https://docs.scipy.org/doc/scipy-1.15.0/release/1.15.0-notes.html) · [Search results](evidence/prior-art.txt) · [NumPy covariance report](../../numpy/numpy-002-cov-weight-scaling/README.md)

## Update, December 23, 2026

SciPy has since moved `lombscargle` to the array API, so [the draft](fix.patch) no longer applies. The [rebased patch](rebased-2026-12-23.patch) for main `ec6d71e11` makes the same change to the weight normalization. All four tests fail on main and pass with it. [Review record](../../../archive/review-2026-12-23/README.md#audited-records-on-december-23)

[Review SCIPY-005](https://github.com/1337isnot1337/scientific-correctness/issues/1) · [Default-branch comparison](../../../prior-art/default-branches.md#scipy-005)
