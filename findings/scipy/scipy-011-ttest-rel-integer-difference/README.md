# SciPy integer subtraction can reverse the paired t-test

`scipy.stats.ttest_rel` can wrap the differences between paired integer observations before computing the statistic. For `uint8` observations `[3, 5, 8]` and `[4, 7, 11]`, the lower-tailed p-value is `0.03708995`. SciPy reports `0.99999742` and reverses the sign of the statistic. The same failure occurs in `scipy.stats.mstats.ttest_rel` with masked unsigned input. [SciPy documentation](https://scipy.github.io/devdocs/reference/generated/scipy.stats.ttest_rel.html) · [Review SCIPY-011](https://github.com/1337isnot1337/scientific-correctness/issues/57)

## Reproduction and reference

Run `python reproduce.py` with the pinned development build. The script subtracts the input pairs as Python integers, computes the mean and squared deviations with exact rational arithmetic, and uses the closed-form Student's t CDF for two degrees of freedom. In the first example the exact differences are `[-1, -2, -3]`, with mean `-2` and sample standard deviation `1`. The t-statistic is `-sqrt(12)` and the lower-tail CDF is `1/2 - sqrt(3/14)`. [NIST paired-test definition](https://www.itl.nist.gov/div898/handbook/prc/section3/prc311.htm) · [Reproducer](reproduce.py) · [Baseline output](evidence/baseline.txt) · [Patched output](evidence/patched.txt)

| Input | Baseline statistic | Reference statistic | Baseline lower-tail p | Reference lower-tail p |
| --- | ---: | ---: | ---: | ---: |
| `uint8`, exact differences `[-1,-2,-3]` | 439.940905 | -3.464102 | 0.99999742 | 0.03708995 |
| `int8`, exact differences `[-127,-128,-129]` | -0.502944 | -221.702503 | 0.33246188 | 0.00001017 |
| `int64`, differences below the dtype minimum | 1.732051 | -5.196152 | 0.88729833 | 0.01754936 |
| `uint64`, three differences around `2**63` | `inf` | -3.464102 | 1.0 | 0.03708995 |
| `int64`, small differences around `2**55` | -3.464102 | -3.464102 | 0.03708995 | 0.03708995 |

## Cause and draft patch

The regular paired test passes `a - b` directly to `ttest_1samp`, where float promotion occurs after the subtraction. The legacy masked test also subtracts before converting to floating point. In the `uint8` example that subtraction produces `[255, 254, 253]`.

The draft uses a shared helper for the subtraction step. It widens narrow integers before subtracting. For wide integers it subtracts their high and low words separately in floating point and then combines the differences. This preserves small differences such as the unit steps in the `int64` control, which a direct cast of the inputs to float64 would erase. The word size follows the backend's available floating-point precision. The remaining calculation uses the existing paired-test logic. [Draft patch and regressions](fix.patch)

SciPy's public decorator can promote mixed `int64` and `uint64` inputs to float before the helper sees them on NumPy. Array API Strict rejects that mixed promotion. The draft covers the reported wraparound in integer subtraction and leaves this separate pre-processing behavior for review.

## Development verification

Tested against a native CPU build of SciPy `2.0.0.dev0+git20261204.5d9605d` at the upstream `main` tip checked on 2026-12-04. The isolated test installation used the same compiled modules for baseline and patch. Only the Python implementation and test files were replaced for the respective runs. [Upstream revision](https://github.com/scipy/scipy/commit/5d9605d01d086dbaa1f41f48636f39adabca85af) · [Commands](evidence/commands.md)

On NumPy and Array API Strict, nine new cases failed on the baseline and four controls passed. With the draft applied, all 13 new cases passed. The paired and one-sample test selection finished with 78 passes and six skips. The six backend regressions passed separately on Dask and on JAX. JAX also matched the exact reference with 64-bit types disabled, both eagerly and under JIT. The additional NumPy check matched 2,080 differences against exact subtraction followed by binary64 rounding, and exercised a batched call and the MArray path. [Baseline regressions](evidence/baseline-tests.txt) · [Patched tests](evidence/patched-tests.txt) · [Dask](evidence/dask-tests.txt) · [JAX](evidence/jax-tests.txt) · [JAX without 64-bit types](evidence/jax-no-x64.txt) · [Controls](verify_controls.py) · [Control output](evidence/controls.txt)

## Prior reports and attempted fixes

Tracker and web searches on 2026-12-04 covered `ttest_rel` with `overflow`, `unsigned`, `uint8`, `integer`, `cast`, and `subtract`, along with the corresponding masked test. SciPy issue #26113 and PRs #26114 and #26135 cover the variance calculation after forming floating-point differences. PR #20883 delegated the paired test to `ttest_1samp`, and PR #20922 repaired masked-test dispatch with the Array API enabled. The searches and review comments checked surfaced no report or patch for integer wraparound in the subtraction itself. [Tracker query](https://github.com/scipy/scipy/issues?q=ttest_rel+overflow) · [Variance issue](https://github.com/scipy/scipy/issues/26113) · [Variance PR #26114](https://github.com/scipy/scipy/pull/26114) · [Variance PR #26135](https://github.com/scipy/scipy/pull/26135) · [Paired-test rewrite](https://github.com/scipy/scipy/pull/20883) · [Masked dispatch PR](https://github.com/scipy/scipy/pull/20922)

## Update, December 23, 2026

lesshaste reported the unsigned case in SciPy issue #27073 on December 8, and ege-arhan opened PR #27075 to convert both samples to floating point first. Both are open. That change corrects 8-, 16- and 32-bit integers in `ttest_rel`. For int64 and uint64 values too large for float64, 69 and 64 of 150 random cases are still wrong, against none with [this draft](fix.patch). It does not change `scipy.stats.mstats.ttest_rel`. [Upstream issue](https://github.com/scipy/scipy/issues/27073) · [Upstream PR](https://github.com/scipy/scipy/pull/27075) · [Review record](../../../archive/review-2026-12-23/README.md#upstream-reports-since-december-3)
