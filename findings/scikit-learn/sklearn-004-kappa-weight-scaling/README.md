# Rescaling sample weights turns a defined Cohen’s kappa into NaN

Three pairs of labels have a Cohen’s kappa of exactly 0.4. Giving every pair the same weight of `2**600` or `2**-600` makes scikit-learn return `NaN`. The class totals, expected disagreement and final score are all representable in float64 at both scales. The undefined result can cause comparisons of annotator agreement to be dropped.

Tested December 4, 2026 on the scikit-learn development branch at `5f8d767e4c65cf91f55486738ddbed226d71c7db`, with scikit-learn 1.10.dev0, Python 3.12.15, NumPy 2.5.5 and SciPy 1.18.1 on CPU. The runtime classification module matched that commit byte for byte. [Pinned implementation](https://github.com/scikit-learn/scikit-learn/blob/5f8d767e4c65cf91f55486738ddbed226d71c7db/sklearn/metrics/_classification.py#L990-L1035) · [Source verification](evidence/source-verification.txt)

## Reproduction

```python
from sklearn.metrics import cohen_kappa_score

for w in (1.0, 2.0**600, 2.0**-600):
    print(cohen_kappa_score([0, 0, 1], [0, 1, 1], sample_weight=[w] * 3))
```

| Weight of every observation | Development version | Exact kappa | Draft patch |
| --- | ---: | ---: | ---: |
| 1 | 0.3999999999999999 | 2/5 | 0.3999999999999999 |
| 2⁶⁰⁰ | NaN | 2/5 | 0.3999999999999999 |
| 2⁻⁶⁰⁰ | NaN | 2/5 | 0.3999999999999999 |
| 2⁻¹⁰⁷⁴ (smallest positive float64) | NaN | 2/5 | 0.3999999999999999 |

The annotators disagree on one of three records. Their respective class frequencies are (2/3, 1/3) and (1/3, 2/3). Under independent assignments the disagreement probability is (2/3)(2/3) + (1/3)(1/3) = 5/9. Cohen’s kappa is therefore 1 − (1/3)/(5/9) = 2/5. Multiplying all observation weights by a common positive factor leaves both probabilities unchanged. [Documented definition](https://scikit-learn.org/dev/modules/generated/sklearn.metrics.cohen_kappa_score.html)

The reproducer also uses exact rational arithmetic on a three-class example with unequal observation weights. The reference scores are 10/43 for ordinary disagreement, 2/57 for linear disagreement and −14/85 for quadratic disagreement. All three become NaN on the baseline at each of the three non-unit scales above. [Reproducer](reproduce.py) · [Baseline output](evidence/baseline-output.txt) · [Patched output](evidence/patched-output.txt)

## Cause and draft patch

The implementation computes expected cell counts as the outer product of the two marginal count vectors divided by their total. It forms the raw products first. At the larger scale these products overflow. At the smaller scale they underflow to zero and the function warns that kappa is undefined.

For nonnegative marginal counts the draft divides the larger marginal in each cell by the total before multiplying by the smaller marginal. The bounded ratio avoids overflowing the product. Dividing the larger marginal also preserves rare disagreements that can disappear if an entire marginal vector is normalized first. For tables whose largest absolute count is positive and below one, the draft first scales all cells up by that count so expected counts can retain precision in the subnormal example. It retains the existing outer-product calculation when a marginal is negative. [Implementation and regression tests](fix.patch)

The draft still returns NaN for the same three records with weights of `1e308`. At that scale the marginal totals themselves overflow before expected counts are formed. The reported correction covers the expected-count calculation when the totals fit. [Boundary check](evidence/boundaries.txt)

## Verification

Nine new regression cases fail on the original code and pass after applying the patch. A tenth case passes both runs. It uses observation weights of `[2**480, 2**-700, 2**-700]` and checks that the rare disagreements survive. Its exact score rounds to 2/3 in float64. The original classification test module passed all 254 executed tests. The patched module passed all 264 executed tests with the same 30 skips. The common metric tests selected for kappa passed 30 with 31 skipped. [Baseline regression run](evidence/baseline-regressions.txt) · [Patched regression run](evidence/patched-regressions.txt) · [Baseline suite](evidence/baseline-suite.txt) · [Patched suite](evidence/patched-suite.txt) · [Common metric suite](evidence/common-tests.txt)

A further 286 comparisons with the rational reference covered exchanged annotators, powers of two from −1010 to 1010, and individual zero, signed, and rare-class controls. The largest absolute difference was below 4 × 10⁻¹⁶. NumPy exercised all three disagreement schemes. Array API Strict 2.6.1 exercised ordinary disagreement. Its linear and quadratic path encounters an existing dtype error in the baseline. Ruff 0.12.2 accepted both upstream files under the project’s lint and format rules. [Control script](verify-controls.py) · [Control output](evidence/controls.txt) · [Test commands](evidence/commands.md)

## Prior art and upstream status

In 2017, scikit-learn issue #8354 explicitly identified overflow in this same outer product with 250,000 integer observations. The related confusion-matrix change widened integer accumulation. The 0.19 release notes credit Joel Nothman and Jon Crall for that fix. The three-record example above uses floating-point weights and reproduces on the current development branch. [Original report](https://github.com/scikit-learn/scikit-learn/issues/8354) · [Closing comment](https://github.com/scikit-learn/scikit-learn/issues/8354#issuecomment-309317379) · [Earlier confusion-matrix discussion](https://github.com/scikit-learn/scikit-learn/issues/7929) · [Release notes](https://github.com/scikit-learn/scikit-learn/blob/5f8d767e4c65cf91f55486738ddbed226d71c7db/doc/whats_new/v0.19.rst#L770-L774)

The Array API change casts counts to the widest supported floating dtype and still forms the marginal product before division. Other relevant work covers dtype policy, backend precision tests and the option for replacing undefined results. The December 4 search covered issue and PR titles, bodies and comments, relevant review threads, release notes, and public downstream references. I found no earlier report or patch specifically addressing this finite float64 scaling example. Independent scientific and patch review are open in the registry. [Array API implementation](https://github.com/scikit-learn/scikit-learn/pull/32619) · [Dtype discussion](https://github.com/scikit-learn/scikit-learn/issues/33373) · [Precision tests](https://github.com/scikit-learn/scikit-learn/pull/34442) · [Undefined-result handling](https://github.com/scikit-learn/scikit-learn/pull/31172) · [Dated search results](evidence/prior-art.json) · [Registry review #40](https://github.com/1337isnot1337/scientific-correctness/issues/40)
