# Perfect integer rankings can receive zero NDCG in scikit-learn

On scikit-learn main, the default ranking metrics give a perfect three-item ranking a normalized discounted cumulative gain at rank one (NDCG@1) of zero. The effect occurs with unsigned scores that include zero and signed scores that include the minimum integer. It affects ordinary discounted cumulative gain (DCG) and label-ranking average precision (LRAP) too. Tested December 4, 2026 with scikit-learn 1.10.dev0 at `5f8d767`, CPython 3.12.15, NumPy 2.5.5 and SciPy `2.0.0.dev0+git20261203.80a1a3e` on Linux CPU. [Upstream revision](https://github.com/scikit-learn/scikit-learn/commit/5f8d767e4c65cf91f55486738ddbed226d71c7db) · [NDCG documentation](https://scikit-learn.org/stable/modules/generated/sklearn.metrics.ndcg_score.html)

```python
import numpy as np
from sklearn.metrics import dcg_score, ndcg_score, label_ranking_average_precision_score

scores = np.array([[0, 1, 2]], dtype=np.uint8)
print(dcg_score([[0, 1, 2]], scores, k=1))                     # 0.0
print(ndcg_score([[0, 1, 2]], scores, k=1))                    # 0.0
print(label_ranking_average_precision_score([[0, 0, 1]], scores))  # 0.5
```

| Input and quantity | Upstream | Exact value | With draft patch |
| --- | ---: | ---: | ---: |
| Three distinct scores, DCG@1 | 0 | 2 | 2 |
| Three distinct scores, NDCG@1 | 0 | 1 | 1 |
| Three distinct scores, LRAP | ½ | 1 | 1 |
| Two tied highest scores, DCG@1 | 0 | 3 | 3 |
| Two tied highest scores, NDCG@1 | 0 | ¾ | ¾ |
| Two tied highest scores, LRAP | ⅓ | ½ | ½ |

The highest-scoring item in the first example has gain 2. The first-position discount is one, so DCG@1 is 2, equal to the ideal gain. The only relevant label for LRAP comes first, so its precision is one. For the tied example the unsigned scores are [0, 254, 255, 255], the gains are [0, 1, 2, 4], and the relevant-label flags are [0, 0, 1, 0]. Either of the last two items can come first, giving mean gain 3 and ideal gain 4. One of the two top labels is relevant, giving LRAP ½. [Reproducer](reproduce.py) · [Main output](evidence/baseline-output.txt) · [Patched output](evidence/patched-output.txt)

## Cause and draft fix

Both metrics negate predicted scores to obtain a descending order using an ascending rank or sort. In uint8, negating [0, 1, 2] produces [0, 255, 254], placing the original zero first. In int8, negating −128 gives −128, again moving the lowest score to the top. The DCG path used when callers explicitly set `ignore_ties=True` sorts the original scores and reverses the index order. The default path averages ties and uses the negation even on a sample with no ties. [LRAP source](https://github.com/scikit-learn/scikit-learn/blob/5f8d767e4c65cf91f55486738ddbed226d71c7db/sklearn/metrics/_ranking.py#L1478-L1500) · [DCG source](https://github.com/scikit-learn/scikit-learn/blob/5f8d767e4c65cf91f55486738ddbed226d71c7db/sklearn/metrics/_ranking.py#L1733-L1748) · [Tie-group calculation](https://github.com/scikit-learn/scikit-learn/blob/5f8d767e4c65cf91f55486738ddbed226d71c7db/sklearn/metrics/_ranking.py#L1786-L1795)

The patch gives both routines the same descending sort key. For fixed-width integers, bitwise complement reverses every comparison and preserves all ties. For example, [0, 1, 2] becomes [255, 254, 253] in uint8. Adjacent int64 and uint64 scores keep their distinct ranks even above the precision of a double. Boolean scores use logical complement and floating scores retain their existing negation. [Draft patch and regression tests](fix.patch)

All 12 regression cases failed on main and passed with the draft. The full ranking test module recorded 264 passes and 36 skips. An independent check enumerated every allowed ordering within each tie group for DCG and counted labels at or above each score for LRAP. Across eight integer dtypes, two floating dtypes and booleans, 7,228 public metric values matched the references within the stated tolerances. Weighted multi-query and sparse-label checks also passed. [Baseline tests](evidence/baseline-tests.txt) · [Patched tests](evidence/patched-tests.txt) · [Independent check](verify_controls.py) · [Check output](evidence/controls.txt) · [Replay commands](evidence/commands.md)

## Upstream status

The December 4 search covered open and closed issues and PRs, comments and inline reviews, commit searches, and release notes. It found no direct report of these integer rank reversals. The original LRAP and DCG contributions discuss ranking and tie semantics. Issue #17639 concerns negative relevance values in the ground truth. The present examples have nonnegative relevance values. [Search record](evidence/prior-art.json) · [Original LRAP PR](https://github.com/scikit-learn/scikit-learn/pull/2804) · [Original released DCG implementation](https://github.com/scikit-learn/scikit-learn/pull/9951) · [Negative relevance discussion](https://github.com/scikit-learn/scikit-learn/issues/17639)

Open PR #34520 ports DCG to the Array API, superseding #31152. Its tie-group path still negates scores. I ran the complete ranking module from PR head `c976646` in the pinned development environment and reproduced both the perfect-ranking failure and all four tied examples. Independent review is open in this registry. [Array API PR](https://github.com/scikit-learn/scikit-learn/pull/34520) · [PR-head module](https://github.com/scikit-learn/scikit-learn/blob/c9766460ed15375ed8972b7431df3c462c901e0c/sklearn/metrics/_ranking.py#L1768-L1785) · [PR-module output](evidence/related-pr-output.txt) · [Review #67](https://github.com/1337isnot1337/scientific-correctness/issues/67)

## Update, December 23, 2026

andreazulian17-bit reported the unsigned case in scikit-learn issue #35738 on December 14, and a later comment there gives the signed minimum. The issue is open. PR #35801 by Abhhikumbhar ranks without negating the scores. It was closed without merging. With its change applied, all seven integer dtypes pass the independent check. [Upstream issue](https://github.com/scikit-learn/scikit-learn/issues/35738) · [Closed PR](https://github.com/scikit-learn/scikit-learn/pull/35801) · [Review record](../../../archive/review-2026-12-23/README.md#upstream-reports-since-december-3)
