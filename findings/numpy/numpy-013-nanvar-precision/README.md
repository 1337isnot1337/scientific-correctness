# NumPy nanvar and nanstd square in the input dtype despite requesting wider precision

The relevant development revision on December 4, 2026 (America/Chicago) was NumPy main [c8fa8d8b9a58](https://github.com/numpy/numpy/commit/c8fa8d8b9a58d4286e5d6d8865da6011c46d45cf). The tests used NumPy `2.7.0.dev0+git20261204.c8fa8d8` built from that exact source with Python 3.14.6. [Source and build verification](evidence/source-check.txt)

These functions document `dtype` as the type used to compute the variance or standard deviation and recommend wider precision for floating-point input. [nanvar documentation](https://numpy.org/doc/stable/reference/generated/numpy.nanvar.html) · [nanstd documentation](https://numpy.org/doc/stable/reference/generated/numpy.nanstd.html)

## Reproduction and reference

Run `python reproduce.py`. With float16 input `[-300, 300, NaN]`, the mean is exactly zero and the two squared deviations are both 90,000. The population variance is 90,000 and the standard deviation is 300. Both are exactly representable in the requested float64 dtype. The script also computes exact rational squared deviations from stored values for float32 and complex64. Explicitly filtering the missing values and calling `var` or `std` with the same dtype gives the expected answers in these examples.

| Input and requested dtype | Main variance | Expected variance | Main standard deviation | Expected standard deviation |
| --- | ---: | ---: | ---: | ---: |
| float16 ±300, float64 result | inf | 90,000 | inf | 300 |
| float32 ±2⁷⁰, float64 result | inf | 2¹⁴⁰ | inf | 2⁷⁰ |
| float32 ±2⁻⁹⁰, float64 result | 0 | 2⁻¹⁸⁰ | 0 | 2⁻⁹⁰ |
| complex64 ±2⁷⁰(1+i), complex128 result | inf+nanj | 2¹⁴¹ | inf+nanj | √2 × 2⁷⁰ |

The underflow case is silent. Adding the wider dtype avoids the overflow in the filtered `var` and `std` path. [Main output](evidence/repro-head.txt) · [Patched output](evidence/repro-patched.txt)

## Cause and patch

`nanvar` uses the requested dtype for the sums but stores the deviations and their squares in place in a copy of the input array. If a square overflows or underflows there, the final wider sum cannot recover it. `nanstd` uses the variance before taking its square root. [Current implementation](https://github.com/numpy/numpy/blob/c8fa8d8b9a58d4286e5d6d8865da6011c46d45cf/numpy/lib/_nanfunctions_impl.py#L1838-L1856)

The [draft patch](fix.patch) promotes the buffer before the subtraction and multiplication when the caller supplies a dtype. The common dtype preserves imaginary components even when the requested reduction dtype is real. The result follows the existing dtype and output-buffer rules. The tests cover real and complex widening, underflow, `where`, `mean`, `correction`, `keepdims`, and output identity.

All ten new cases failed on the baseline and passed with the draft. The patched missing-data and core numeric suites recorded 3,011 passes, 119 skips, and one expected failure. An independent check compared 72 row-wise statistics with exact rational variances, including dtype, output identity, and input preservation checks. [Baseline tests](evidence/test-head.txt) · [Patched tests](evidence/test-patched.txt) · [Test commands](evidence/commands.md) · [Reference checker](check_reference.py) · [Reference results](evidence/reference-check.txt)

The tested output buffers match the requested dtype. A narrower `out` can overflow during a separate intermediate write, including in the regular mean and variance routines. [Output-buffer screening](../../../screening/numpy-nan-reduction-overflow/README.md)

## Upstream status

The December 4 search covered issues, pull requests, indexed comments, release notes, and the development source. Open issue #8000 identifies the original-dtype subtraction as the cause of a spurious warning for real input with a complex requested dtype. PR #14528 and issue #8237 discuss raising the default intermediate precision for float16 in regular `var` and `std`. Issue #9631 concerns a nonzero variance on constant arrays due to rounding in the mean. The searches turned up no report of these overflow and underflow examples with explicit wider precision, or a patch for the missing-aware reductions. [Search evidence](evidence/upstream-check.txt) · [Related cast warning](https://github.com/numpy/numpy/issues/8000) · [Default precision proposal](https://github.com/numpy/numpy/pull/14528) · [Constant-array report](https://github.com/numpy/numpy/issues/9631)

## Registry review

An independent review on December 23, 2026 confirmed the finding. [Review record](../../../archive/review-2026-12-23/README.md) · [Review #76](https://github.com/1337isnot1337/scientific-correctness/issues/76)
