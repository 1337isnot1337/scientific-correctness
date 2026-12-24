# statsmodels Kaplan–Meier survival can rise after reaching zero

`SurvfuncRight` can return a strictly positive Kaplan–Meier estimate after an earlier event took the estimate to zero. With delayed entry, a new group can enter the risk set after an event affects everyone previously at risk.

## Reproduction and reference

Run [reproduce.py](reproduce.py) with the statsmodels development build installed. The three observations enter at times `[0, 2, 2]` and exit at `[1, 3, 4]`. The first two exits are events, and the third is censored. The risk sets at event times have sizes `1` and `2`, so the exact Kaplan–Meier factors are `1 - 1/1 = 0` and `1 - 1/2 = 1/2`. Their cumulative products are both zero. R's `survival` `3.8-14`, built from current development source, also gives zero at both event times and at the subsequent censoring time. [Kaplan–Meier product with delayed entry, Stata Press](https://www.stata-press.com/books/preview/saus3r-preview.pdf#page=19) · [Pinned R survival revision](https://github.com/therneau/survival/commit/6bc670d2faa0dc97c17df2b3f468495e2de53e58) · [R output](evidence/reference-r.txt)

| Event time | At risk | Actual survival | Expected survival |
| ---: | ---: | ---: | ---: |
| `1` | `1` | `0.0` | `0.0` |
| `3` | `2` | `4.9999999999999734e-17` | `0.0` |

## Root cause and patch

The implementation substitutes `1e-16` for a zero factor before summing logarithms. It restores zero only at the index of that factor, allowing later cumulative products to retain the substituted mass. The patch computes the log factors with `log1p(-d/n)`, capping `d/n` at one because a weighted risk set with delayed entry can round slightly below its event weight. A zero factor becomes negative infinity, which carries through later log products and exponentiates to zero. The regression checks the event times, risk sets, and exact zero probabilities. A second test covers the weighted rounding case. [Patch](fix.patch)

## Current development validation

Reproduced on a native editable build of current `main` under Python 3.14.10. The shallow checkout reports `0.1.dev1+g64d1362e2.d20261204` with the local test change present. The regression failed before the implementation change. The patched duration suite passed all 156 tests, and Ruff and the Git whitespace check passed. [Pinned development revision](https://github.com/statsmodels/statsmodels/commit/64d1362e2ddc1519d11aad0eb9f17fb6fd00d677) · [Current development output](evidence/development.txt) · [Patched output](evidence/patched.txt) · [Before tests](evidence/before-tests.txt) · [After tests](evidence/after-tests.txt)

**Audit, December 4, 2026.** Without the cap, the draft returned NaN instead of zero when rounding put a weighted risk set below its event weight. Four observations with weight 0.1, one with delayed entry, gave survival probabilities `[0, nan]`. In a random search, 9,329 of 20,000 weighted cases produced a non-finite value. The unpatched code returns zero there. With the cap, the search found no non-finite values, the weighted test passed before and after the change, and the nightly duration suite passed 128 tests. [Audit record](../../../archive/audit-2026-12-04/README.md#statsmodels-001)

## Prior reports and attempted fixes

The development changelog has recent fixes for `SurvfuncRight` event times, quantile ties, and Hall–Wellner confidence bands. PRs #10649 and #10804 discuss delayed entry in the calculation of those bands. Searches of public issue and pull request titles, bodies, and comments for delayed entry, zero survival, and a nonmonotone Kaplan–Meier estimate found no public report or patch for the substituted mass carrying forward. [Hall–Wellner PR #10649](https://github.com/statsmodels/statsmodels/pull/10649) · [Follow-up PR #10804](https://github.com/statsmodels/statsmodels/pull/10804) · [Pinned development changelog](https://github.com/statsmodels/statsmodels/blob/64d1362e2ddc1519d11aad0eb9f17fb6fd00d677/docs/source/release/version0.16.0.rst)

## Update, December 23, 2026

The error remains on main `20eb31a52`. Survival rose after reaching zero in 387 of 3,918 random delayed-entry samples. Main now finds the zero factors with `isclose`, so [the draft](fix.patch) no longer applies. The [rebased patch](rebased-2026-12-23.patch) sets those factors to zero before taking logarithms. With it no sample rises, and every estimate matches the exact product limit. Both tests pass. [Review record](../../../archive/review-2026-12-23/README.md#audited-records-on-december-23) · [Output](../../../archive/review-2026-12-23/output/statsmodels-001.txt)

[Review STATSMODELS-001](https://github.com/1337isnot1337/scientific-correctness/issues/34) · [Default-branch comparison](../../../prior-art/default-branches.md#statsmodels-001)
