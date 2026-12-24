# Weighted quantiles can drop the minimum or maximum observation with positive weight

NumPy’s weighted 100th percentile can report the second-largest observation, even when every observation has weight 1. For the integers 0 through 4095, requesting the maximum with a float16 probability returns **4094**. The maximum is **4095**. A two-observation example also reproduces with the default float64 probability.

Tested on December 4, 2026 using a fresh CPU build of NumPy 2.7.0.dev0 at `a595280102bbf157cd583a72df75d3ac9bfc7181`, the upstream default-branch tip, with CPython 3.14.10 on Linux x86-64. The regression runs used separate copies of the resulting wheel. [Pinned implementation](https://github.com/numpy/numpy/blob/a595280102bbf157cd583a72df75d3ac9bfc7181/numpy/lib/_function_base_impl.py#L4880-L4916) · [Source and wheel verification](evidence/source-verification.txt)

## Reproduction and reference

```python
import numpy as np

values, counts = [10, 20], [4095, 1]
q = np.float16(1)
print(np.quantile(values, q, weights=counts, method="inverted_cdf"))  # 10
print(np.quantile(np.repeat(values, counts), q, method="inverted_cdf"))  # 20
```

For integer frequency weights, repeating each observation its specified number of times gives the same empirical distribution. In this case only 4095 of the 4096 observations are at or below 10. That falls short of the coverage required for the 100th percentile. At probability zero, NumPy’s adopted convention is to select the smallest observation with positive weight. [Weighted quantile definition](https://numpy.org/doc/stable/reference/generated/numpy.quantile.html) · [Upstream endpoint convention](https://github.com/numpy/numpy/pull/27549)

| Data and request | Current NumPy | Reference | Draft patch |
| --- | ---: | ---: | ---: |
| Values 10, 20 with counts 4095, 1 and float16 probability 1 | 10 | 20 | 20 |
| Same counts and float64 probability 1 | 20 | 20 | 20 |
| Values 10, 20 with counts 2⁵⁴, 1 and float64 probability 1 | 10 | 20 | 20 |
| Integers 0 through 4095, all unit weights, float16 probability 1 | 4094 | 4095 | 4095 |
| Values 0 through 4 with weights 0, 1, 2²⁶, 1, 0 and float16 probabilities [1, 0.5, 0] | [2, 2, 2] | [3, 2, 1] | [3, 2, 1] |

The last row also reproduces with float64 probabilities and weights of `[0, 2.**-600, 2.**600, 2.**-600, 0]`. The reproducer compares each result with the cumulative frequencies computed using exact rational arithmetic. It checks `quantile`, `percentile`, `nanquantile`, and `nanpercentile`. [Reproducer](reproduce.py) · [Baseline results](evidence/baseline-output.txt) · [Patched results](evidence/patched-output.txt)

## Cause and draft correction

NumPy sorts the observations, accumulates the weights in float64, normalizes the cumulative weights, and casts the resulting probabilities to the requested probability dtype. In the two-observation example, the cumulative probability at 10 is exactly 4095/4096. Conversion to float16 rounds it to 1, so a left-sided search stops at 10. With float64 weights of 2⁵⁴ and 1, adding the final unit already rounds away its contribution. At the lower endpoint, a small positive cumulative probability can round to zero and be mistaken for leading observations with zero weight.

For requested probabilities zero and one, the draft reads the first and last nonzero weights along the sorted axis. It uses those locations as the output indices. Each endpoint scan runs only if the caller requests that endpoint. Other requested probabilities go through the existing cumulative-distribution search. [Draft patch and regression tests](fix.patch)

The change applies to endpoints. For example, a float16 probability of 0.5 with counts 4095 and 4097 on values 10 and 20 returns 10 in both versions, while exact arithmetic gives 20. The original implementation deliberately rounds interior thresholds to the query dtype to handle cases such as float32(0.4). Upstream also has an explicit regression expecting rejection if the float64 total of finite weights overflows. [Original dtype rationale](https://github.com/numpy/numpy/blob/a595280102bbf157cd583a72df75d3ac9bfc7181/numpy/lib/_function_base_impl.py#L4894-L4900) · [Upstream overflow expectation](https://github.com/numpy/numpy/blob/a595280102bbf157cd583a72df75d3ac9bfc7181/numpy/lib/tests/test_function_base.py#L4757-L4774) · [Interior comparison](evidence/interior.txt)

## Verification

All eight regressions failed on the original code, which returned [2, 2, 2] in each case. All eight passed after patching. The two affected test modules together passed 2803 existing tests before the change and 2811 tests afterward, with the same 191 skips. Ruff 0.16.10 passed on both changed files. [Commands](evidence/commands.md) · [Baseline regressions](evidence/baseline-regressions.txt) · [Patched regressions](evidence/patched-regressions.txt) · [Baseline modules](evidence/baseline-suite.txt) · [Patched modules](evidence/patched-suite.txt)

A further 288 exact comparisons covered axes, strided data, output shape and caller-provided output arrays. Another 288 comparisons used expanded integer frequencies with ties and permutations. Controls covered missing observations, object-valued inputs, shared query/output memory, tuple axes, and invalid-weight handling. [Control script](verify-controls.py) · [Control output](evidence/controls.txt)

## Prior art and upstream status

The 2024 fix from lorentzenchr addressed the zero quantile when leading sorted observations have **actual zero weights**. It establishes which observations belong in the answer. It does not distinguish a positive weight whose cumulative probability rounds to zero or one. The positive-weight examples above still fail on the tested revision. [Earlier fix](https://github.com/numpy/numpy/pull/27549) · [Backport](https://github.com/numpy/numpy/pull/27563) · [NumPy changelog](https://github.com/numpy/numpy/blob/a595280102bbf157cd583a72df75d3ac9bfc7181/doc/changelog/2.2.0-changelog.rst#L310)

There is related precedent for loss of cumulative mass. Issue #24443 includes a report of a downstream weighted-quantile calculation affected by limited-precision cumulative sums. Issue #9329 records a weighted-percentile implementation affected by the difference between two sums. In October 2026, mir-stat PR #209 handled small weights lost near a rounded cumulative boundary in the Harrell–Davis estimator. [Downstream report in NumPy’s tracker](https://github.com/numpy/numpy/issues/24443#issuecomment-2576368885) · [Earlier weighted-percentile report](https://github.com/numpy/numpy/issues/9329#issuecomment-320894988) · [mir-stat fix](https://github.com/libmir/mir-stat/pull/209)

The December 4 search covered NumPy issue and PR titles, bodies and comments, relevant code-review discussions, changelogs, the original weighted implementation, and public downstream reports. I found no earlier NumPy report or patch specifically addressing these positive-weight endpoint failures in its public quantile functions. Independent review is open in the registry. [Original weighted implementation](https://github.com/numpy/numpy/pull/24254) · [Dated queries and results](evidence/prior-art.json) · [Registry review #42](https://github.com/1337isnot1337/scientific-correctness/issues/42)

## Update, December 23, 2026

nilparra-dev opened NumPy PR #33590 for the same endpoint failures on December 4. It is still open. With its change applied to the December 19 nightly (`46adbee`), every line of this record's reproducer matches the exact value. [Upstream PR](https://github.com/numpy/numpy/pull/33590) · [Review record](../../../archive/review-2026-12-23/README.md#upstream-reports-since-december-3)
