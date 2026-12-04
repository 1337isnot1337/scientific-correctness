# scikit-learn absolute-error metrics can wrap integer residuals

Reproduced on current scikit-learn main [5f8d767e4c65](https://github.com/scikit-learn/scikit-learn/commit/5f8d767e4c65cf91f55486738ddbed226d71c7db), version `1.10.dev0`, checked December 4, 2026 (America/Chicago). The test environment combined exact current Python sources with compiled extensions from the scientific Python development wheel. [Source verification](evidence/source-check.txt)

## Reproduction

Run `python reproduce.py`. The reference converts each array element to an arbitrary-precision Python integer before subtraction. It takes the median and maximum of the absolute differences. Both metrics should be symmetric in these inputs. [Metric definitions](https://scikit-learn.org/dev/modules/model_evaluation.html#median-absolute-error)

| Input | Metric | Current main, forward and reversed | Reference and patched |
| --- | --- | --- | ---: |
| `uint8` vectors `[0, 2, 4]` and `[2, 5, 9]` | Median absolute error | 3 and 253 | 3 |
| Same vectors | Max error | 254 and 5 | 5 |
| `int8` vectors `[100, -128]` and `[-100, 0]` | Median absolute error | −36 in both orders | 164 |
| Same vectors | Max error | 56 in both orders | 200 |
| `uint64(2**63 + 1)` and `int64(2**63 - 1)` | Both metrics | 0 in both orders | 2 |

[Current output](evidence/repro-head.txt) · [Patched output](evidence/repro-patched.txt)

## Cause and patch

Both functions subtract the input arrays before taking the absolute value. Subtraction can wrap in a fixed-width integer dtype, and the smallest signed value can stay negative when passed to integer absolute value. NumPy promotes mixed `int64` and `uint64` subtraction to float64, which rounds the two large operands to the same value in the mixed example. [Current median implementation](https://github.com/scikit-learn/scikit-learn/blob/5f8d767e4c65cf91f55486738ddbed226d71c7db/sklearn/metrics/_regression.py#L946-L963) · [Current max implementation](https://github.com/scikit-learn/scikit-learn/blob/5f8d767e4c65cf91f55486738ddbed226d71c7db/sklearn/metrics/_regression.py#L1368-L1375)

[fix.patch](fix.patch) shares the residual calculation. When integer operands are exactly representable in the working float, it converts them before subtracting. For NumPy operands with the same integer signedness outside that range, it orders them first and computes the nonnegative difference in `uint64`. The remaining wide integer cases subtract in two parts and combine the magnitude after handling the borrow. This preserves a unit difference near the `int64` limit and handles mixed signed and unsigned inputs. The metric reductions still return floating-point results. The integer path applies when both validated arrays have integral or boolean dtype.

Six of the eight new cases failed on main and both controls passed. All eight passed after the patch, including weighted multioutput median and symmetric boolean input. NumPy and Array API Strict each agreed with Python integers on 29,241 residuals and 81 maxima across all nine tested integer and boolean dtypes. With floating-point precision forced to float32 in the calculation, the same Strict check stayed within one ULP. That forced test exercises the arithmetic independently of backend device availability. [Baseline results](evidence/test-head.txt) · [Patched regression results](evidence/test-patched.txt) · [Metrics suite](evidence/test-metrics-patched.txt) · [Range verification](evidence/integer-range-check.txt)

The full metrics suite recorded 4,142 passes, 4,227 skips, and two expected failures. All 42 regression tests also passed with this patch and the [deviance patch](../../../sklearn-006-deviance-near-equality/README.md) applied together. [Combined test output](evidence/test-combined-regression.txt)

A single-host NumPy timing at 100,000 small `int64` pairs measured 0.30 to 0.51 ms per call for max error and 0.51 to 1.22 ms for median absolute error, before and after the patch. The wide-integer path uses extra array operations, with additional cost measured near the signed limit. [Timing sample](evidence/timing-sample.txt)

## Upstream status

Searches covered open and closed issues, PRs, indexed comments, public web results, and tagged and upcoming changelog entries. I found no specific public report or fix for the subtraction in these two metrics. Issue #28827 reported analogous wraparound in `mean_squared_error()` and raised the concern for metrics generally. That function now converts its operands before subtraction. PR #33778 makes the median reducer accept integer data on PyTorch by converting after the subtraction, so it leaves the incorrect residuals shown here. [Search record](evidence/upstream-check.txt) · [MSE issue #28827](https://github.com/scikit-learn/scikit-learn/issues/28827) · [Array API PR #33778](https://github.com/scikit-learn/scikit-learn/pull/33778)

The local draft includes AI-assisted code. Human review is pending.

## Registry review

This study accompanies [the existing registry case](../../README.md). [Review #32](https://github.com/1337isnot1337/scientific-correctness/issues/32)
