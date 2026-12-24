# Scikit-learn max_error wraps integer residuals

Scikit-learn `1.10.dev0` from main at
`5f8d767e4c65cf91f55486738ddbed226d71c7db` reports a maximum
absolute error of 255 for `uint8` targets `[1, 4]` and predictions
`[2, 3]`. Both individual errors are exactly 1.
The reproduction ran on CPython 3.12 with NumPy 2.5.5.
[Pinned source](https://github.com/scikit-learn/scikit-learn/blob/5f8d767e4c65cf91f55486738ddbed226d71c7db/sklearn/metrics/_regression.py#L1341-L1372) · [Main verification](evidence/current-main.tsv)

## Reproduce

```python
import numpy as np
from sklearn.metrics import max_error

y_true = np.array([1, 4], dtype=np.uint8)
y_pred = np.array([2, 3], dtype=np.uint8)
print(max_error(y_true, y_pred))
```

The reference computes each difference and absolute value with
arbitrary-precision Python integers, then converts the maximum
to the float specified by the public API.
[Documented formula](https://scikit-learn.org/dev/modules/model_evaluation.html#max-error)

| Input | Unpatched main | Reference and patched |
| --- | ---: | ---: |
| `uint8` `[1, 4]` versus `[2, 3]` | 255 | 1 |
| `int8` minimum versus maximum | 1 | 255 |
| `int64` minimum versus maximum | 1 | `float(2**64 - 1)` |
| `uint64` `2**63` versus `2**63 + 1` | `float(2**64 - 1)` | 1 |
| `uint64` `2**63` versus `int64` `2**63 - 1` | 0 | 1 |

An `int64` case with adjacent integers near `2**60` already
returns 1. It is a control against a fix that converts both
operands to float before subtracting.
[Reproducer](reproduce.py) · [Unpatched output](evidence/before.txt) · [Patched output](evidence/after.txt)

## Root cause and patch

`max_error` validates numeric arrays but subtracts the operands
in their input dtypes. The unsigned subtraction of 2 from 1
wraps to 255 before the absolute value. Signed subtraction can
wrap too. In a mixed signed and unsigned 64-bit case, NumPy
promotes to float64 before subtracting and rounds distinct integers
to the same value.

The draft divides each integer operand into a quotient and
remainder in base four. The differences of the quotients fit
in a signed integer even across the full mixed 64-bit range.
After taking magnitudes and borrowing as needed, both parts
are nonnegative, so lexical order gives the exact maximum.
The result is reconstructed using Python integers and converted
to float at the public return. Existing floating-point
inputs use their original arithmetic path. [Patch](fix.patch)

## Prior art and verification

Issue #28827 reports narrow-integer overflow in
`mean_squared_error`. PR #29212 added Array API support for
`max_error`. I found no exact report or fix for wrapped
residuals inside `max_error` in the searched tracker, commit
messages, release notes, or earlier reviews.
[Related MSE report](https://github.com/scikit-learn/scikit-learn/issues/28827) · [Array API PR](https://github.com/scikit-learn/scikit-learn/pull/29212) · [Search log](evidence/prior-art.txt)

Ten regression cases fail on main, while two large-integer
precision controls already pass. All twelve pass with the draft.
The full regression test module reports 40 passes. Selected
common metric checks report 14 passes and 19 optional skips.
An independent check against Python integer arithmetic agrees on
904 cases each for NumPy, Array API Strict, and an Array API Strict
device that lacks float64. The patch applies to the verified main
commit and passes the project's pinned Ruff checks.
[Unpatched regressions](evidence/regression-before.txt) · [Patched regression suite](evidence/regression-tests.txt) · [Common metric tests](evidence/common-tests.txt) · [Independent oracle output](evidence/integer-oracle.txt)

The local draft includes AI-assisted code and has received no
human review.

## Update, December 23, 2026

lance-lii reported the same wraparound in `max_error` and `median_absolute_error` in scikit-learn issue #35640 on December 7. It is still open. [Upstream issue](https://github.com/scikit-learn/scikit-learn/issues/35640) · [Review record](../../../archive/review-2026-12-23/README.md#upstream-reports-since-december-3)

[Review SKLEARN-002](https://github.com/1337isnot1337/scientific-correctness/issues/32) · [Default-branch comparison](../../../prior-art/default-branches.md#sklearn-002)

## Supplemental investigation

The integer residual study also covers median absolute error, mixed signedness, and backend range checks. [Reproduction and draft patch](supplemental/sklearn-integral-absolute-errors/README.md)
