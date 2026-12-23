# SciPy power divergence gives incorrect p-values near its logarithmic limits

Reproduced on December 4, 2026 (America/Chicago), at SciPy main [5d9605d01d08](https://github.com/scipy/scipy/commit/5d9605d01d086dbaa1f41f48636f39adabca85af). The compiled runtime came from development wheel `2.0.0.dev0+git20261201.9542bb9` with NumPy `2.6.0.dev0+git20261129.61ae52f` and Python 3.12.3. The report checks the baseline implementation, wrapper, and contingency module against the corresponding files from main. [Source verification](evidence/source-check.txt)

## Reproduction and reference

Run `python reproduce.py`. Use `power_divergence([23, 17], [20, 20], lambda_=l)` with positive counts and equal totals. For nonzero `l` other than −1, the Cressie–Read statistic is the sum of `2*x*((x/y)**l - 1)/(l*(l+1))` over observed counts `x` and expected counts `y`. The reference script evaluates that formula with 400-digit decimal arithmetic on the exact stored floating-point value of `l`. For two categories the chi-square tail with one degree of freedom is `erfc(sqrt(statistic / 2))`. [Development API reference](https://scipy.github.io/devdocs/reference/generated/scipy.stats.power_divergence.html) · [Cressie–Read formula, equation A1](https://journals.ametsoc.org/view/journals/wefo/38/9/WAF-D-22-0201.1.xml)

| `lambda_` | Main statistic | Main p-value | Reference statistic | Reference p-value |
| --- | ---: | ---: | ---: | ---: |
| `1e-15` | 6.43929354 | 0.01116230 | 0.90340575 | 0.34187014 |
| `-1e-15` | −2.44249065 | NaN | 0.90340575 | 0.34187014 |
| `1e-17` | 0 | 1 | 0.90340575 | 0.34187014 |
| `-1 + 2**-52` | −28 | NaN | 0.91027948 | 0.34004027 |
| `-1 - 2**-52` | 20 | 0.00000774 | 0.91027948 | 0.34004027 |

The first and last cases would reject at the 5% level when the reference would not. Both exact-limit calls, `lambda_=0` and `lambda_=-1`, use separate log-likelihood formulas and agree with the reference. [Baseline output](evidence/repro-head.txt) · [Patched output](evidence/repro-patched.txt)

## Cause and patch

Near zero, the intermediate ratio raised to `lambda_` rounds close to 1, and subtracting 1 discards much of the signal. Near −1, individually large contributions nearly cancel after division by `lambda_+1`. [Current implementation](https://github.com/scipy/scipy/blob/5d9605d01d086dbaa1f41f48636f39adabca85af/scipy/stats/_stats_py.py#L7272-L7293)

The [draft patch](fix.patch) uses `expm1(lambda_ * log(ratio))` within 0.25 of the zero limit, with `log1p` for ratios close to 1. When the product is smaller than working precision, the quotient uses the logarithmic limit directly. Within 0.25 of −1, it first swaps observed and expected counts and changes the exponent to `-1 - lambda_`. This preserves the power term because `x*(x/y)**l = y*(y/x)**(-1-l)`. The patch adds the net count difference separately to preserve the formula for slightly unequal totals that pass validation. It preserves the baseline NaN when a negative exponent meets a zero observed count in the −1 branch.

The draft targets cancellation near the exponent limits. A separate close-count control outside those intervals still shows loss from the existing formula. For example, with float32 counts `[2507, 8493]` and `[2500, 8500]`, the exponent immediately below −1.25 gives about 0.02946 instead of 0.02533.

All 28 new cases failed on main and passed with the draft on NumPy and Array API Strict. The combined stats and contingency suites recorded 2,413 passes, 84 skips, and six expected failures. An additional 344 two-category comparisons against the Decimal formula passed across two dtypes and two backends. Separate checks covered contingency tables, NaN omission, slightly unequal totals, zero counts, and nearly equal observed and expected counts. [Baseline tests](evidence/test-head.txt) · [Patched suites](evidence/test-patched.txt) · [Test commands](evidence/commands.md) · [Reference checker](check_reference.py) · [Reference check output](evidence/reference-check.txt)

## Upstream status

The December 4 search covered open and closed issues, pull requests, indexed comments, release notes, and the original implementation. PR #2559 introduced the direct power-difference expression in 2013. Issue #12282 and PR #13193 concern the requirement that both sets of counts have equal totals. Issue #13362 concerns the validation change. PR #20753 added Array API support. The searches found no matching report or proposed fix for incorrect statistics near the two exponent limits. [Search record](evidence/upstream-check.txt) · [Original implementation PR](https://github.com/scipy/scipy/pull/2559) · [Totals discussion](https://github.com/scipy/scipy/issues/12282) · [Totals change](https://github.com/scipy/scipy/pull/13193) · [Array API PR](https://github.com/scipy/scipy/pull/20753)

## Registry review

An independent review on December 23, 2026 confirmed the finding. [Review record](../../../archive/review-2026-12-23/README.md) · [Review #60](https://github.com/1337isnot1337/scientific-correctness/issues/60)
