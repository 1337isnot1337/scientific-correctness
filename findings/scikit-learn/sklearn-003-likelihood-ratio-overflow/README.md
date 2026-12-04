# scikit-learn likelihood ratios can reverse direction after rescaling integer weights

`sklearn.metrics.class_likelihood_ratios` can return incorrect likelihood ratios when integer sample weights make the intermediate products overflow. Multiplying all weights by the same constant should leave both ratios unchanged. In this reproduction, the positive ratio drops below `1` and the negative ratio rises above `1`, reversing the direction of both results.

## Reproduction and reference

Run `python reproduce.py` with NumPy and scikit-learn installed. Four records represent one true negative, false positive, false negative, and true positive, with respective weights `[3, 1, 2, 6]`. The true-positive rate is `6/8` and the false-positive rate is `1/4`. The exact positive likelihood ratio is `(6/8)/(1/4) = 3`. The exact negative likelihood ratio is `(2/8)/(3/4) = 1/3`. Both are independent of the common weight factor. [Development API and formulas](https://scikit-learn.org/dev/modules/generated/sklearn.metrics.class_likelihood_ratios.html)

| Common weight factor | Actual `LR+`, `LR-` | Expected `LR+`, `LR-` |
| ---: | --- | --- |
| `1` | `3.0`, `0.3333333333333333` | `3`, `1/3` |
| `1,000,000,000` | `0.694156990786306`, `1.4405963107383684` | `3`, `1/3` |

## Root cause and patch

`confusion_matrix` uses `int64` for integer weights. The likelihood ratios multiply cell counts by row totals in that dtype. The affected product here is `24 × 10^18`, above the largest signed 64-bit integer, even though every count and row total fits. The patch casts the four confusion counts to float64 before taking sums and products. The regression exercises the overflowing scale against the analytic ratios. [Patch](fix.patch)

## Current development validation

Reproduced on a native editable build of [upstream `main` at `5f8d767e4`](https://github.com/scikit-learn/scikit-learn/commit/5f8d767e4c65cf91f55486738ddbed226d71c7db), reporting `1.10.dev0` under Python 3.14.10. The new test failed on both ratios before the patch. The classification test module passed with 255 tests and 30 skips after the patch. The run treated scalar multiplication overflow warnings as errors. [Current development output](evidence/development.txt) · [Patched output](evidence/patched.txt) · [Before tests](evidence/before-tests.txt) · [After tests](evidence/after-tests.txt)

## Prior reports and attempted fixes

The December 3, 2026 search covered issues, pull requests, comments, and reviews for `class_likelihood_ratios`, sample weighting, overflow, the feature’s source history, and its changelog. The original implementation and subsequent warning fixes address undefined ratios when class support is absent. Issue #9622 reported integer overflow in a different classifier metric, `matthews_corrcoef`, which now casts its confusion matrix before computing products. I found no report or patch applying the same protection to class likelihood ratios. [Original feature PR #22518](https://github.com/scikit-learn/scikit-learn/pull/22518) · [Recent warning fix #35212](https://github.com/scikit-learn/scikit-learn/pull/35212) · [Earlier Matthews overflow report #9622](https://github.com/scikit-learn/scikit-learn/issues/9622)

This local patch includes code written with AI assistance. A human has not yet reviewed it.

[Review SKLEARN-003](https://github.com/1337isnot1337/scientific-correctness/issues?q=is%3Aissue+SKLEARN-003+in%3Atitle) · [Default-branch comparison](../../../prior-art/default-branches.md#sklearn-003)
