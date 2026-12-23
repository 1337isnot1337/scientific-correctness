# survival brier() delays the effect of censoring past its observed time

Verified on upstream development version 3.8-14 at [6bc670d2faa0](https://github.com/therneau/survival/commit/6bc670d2faa0dc97c17df2b3f468495e2de53e58), using R 4.3.3. Tested on December 3, 2026 (America/Chicago). [CRAN package](https://cran.r-project.org/web/packages/survival/) · [development source](https://github.com/therneau/survival/blob/6bc670d2faa0dc97c17df2b3f468495e2de53e58/R/brier.R)

## Reproduction and reference

Run `Rscript reproduce.R` with the current development version installed. The three subjects have observed times 1, 2, and 4, with the second subject censored. Their hazard ratios are fixed at 1, 2, and 4. The sole Breslow hazard increment by all three evaluation times is 1/7, so the event probabilities equal `1 - exp(-c(1, 2, 4)/7)`. The outcomes used for squared-error scoring are 1, 0, and 0.

Censoring happens after deaths at the same recorded time under the package's documented convention. At time 2 each observation gets weight 1/3. Immediately after time 2 the estimated probability of remaining uncensored is 1/2. The already observed event keeps its original weight, the censored subject's weight is zero, and the third subject gets weight 2/3. Apply those weights to the squared errors to obtain the expected Brier score. `rttright()` independently gives the same result in this example. [survival vignette](https://github.com/therneau/survival/blob/6bc670d2faa0dc97c17df2b3f468495e2de53e58/vignettes/redistribute.Rnw)

| Evaluation time | Expected | Unpatched | Patched |
| --- | ---: | ---: | ---: |
| 2.00 | 0.3342370474136417 | 0.3342370474136417 | 0.3342370474136417 |
| 2.25 | 0.3768059732307300 | 0.3342370474136417 | 0.3768059732307300 |
| 3.00 | 0.3768059732307300 | 0.3768059732307300 | 0.3768059732307300 |

At 2.25 the reported effective sample size is also wrong. It is 3 instead of 1.8. The error can affect both the raw and the scaled Brier score, since the same weights enter the model and baseline losses.

## Cause and patch

To order tied deaths before censorings, `brier()` moves every censoring time forward by half the smallest gap between observed times. It also uses those shifted times to decide which subjects remain under observation. In this example it moves the censoring at 2 to 2.5 and includes the subject in the score at 2.25. There are no tied observations in the reproduction.

[fix.patch](fix.patch) keeps observed times and uses the weighted risk-set counts from the reverse Kaplan–Meier fit. At each censoring time, the risk set consists of the people censored then plus those still observed at the next distinct time. The ratio remaining after censoring gives the survival factor without subtracting same-time event weights from a potentially much larger total. It looks up the left limit of the censoring curve for `ties=TRUE`. The `ties=FALSE` calculation still uses the ordinary reverse-fit survival curve and right-continuous lookup.

The added tests check an exact censoring horizon, a horizon immediately afterward, and a genuine death/censoring tie. The original Brier example and the new tests pass with the patched development install. The new test fails on the unpatched development install. Full package checks were outside this run.

## Upstream status

The expanded [prior-art review](../../../prior-art/thread-audit-2026-12-04/README.md#survival-brier-counts-censored-subjects-after-their-observed-time) traced the behavior to 2021. The same package already adjusted its companion `rttright()` function to account for evaluation horizons. The issue and PR conversation scan found no report of the current `brier()` failure. The NEWS entry about an incorrect censoring distribution concerns `finegray()`. [Brier export report](https://github.com/therneau/survival/issues/191) · [start–stop ID report](https://github.com/therneau/survival/issues/247) · [NEWS](https://github.com/therneau/survival/blob/6bc670d2faa0dc97c17df2b3f468495e2de53e58/inst/NEWS.Rd)

Recorded evidence is in [repro-release.txt](evidence/repro-release.txt), [repro-dev.txt](evidence/repro-dev.txt), [repro-patched.txt](evidence/repro-patched.txt), [test-dev.txt](evidence/test-dev.txt), [test-patched.txt](evidence/test-patched.txt), and [upstream-check.txt](evidence/upstream-check.txt). The patch and evidence are local.

## Registry review

An independent review on December 23, 2026 confirmed the finding. [Review record](../../../archive/review-2026-12-23/README.md) · [Review #56](https://github.com/1337isnot1337/scientific-correctness/issues/56)
