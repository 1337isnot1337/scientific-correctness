"""Compare public ranking metrics with label counts and admissible permutations."""
from fractions import Fraction
from itertools import permutations, product
from math import fsum, log2

import numpy as np
from scipy.sparse import csr_array
from sklearn.metrics import dcg_score, ndcg_score
from sklearn.metrics import label_ranking_average_precision_score as lrap


def dcg_reference(gains, values, k):
    # Give equal weight to every ordering consistent with the score comparisons.
    orders = [p for p in permutations(range(len(values)))
              if all(values[i] >= values[j] for i, j in zip(p, p[1:]))]
    return fsum(fsum(gains[i] / log2(rank + 2) for rank, i in enumerate(p[:k]))
                for p in orders) / len(orders)


def lrap_reference(labels, values):
    positives = [i for i, rel in enumerate(labels) if rel]
    if not positives:
        return 1.0
    fractions = []
    for i in positives:
        selected = [j for j, score in enumerate(values) if score >= values[i]]
        fractions.append(Fraction(sum(labels[j] for j in selected), len(selected)))
    return float(sum(fractions) / len(positives))


checks = 0
for dtype in (np.int8, np.uint8, np.int16, np.uint16, np.int32, np.uint32,
              np.int64, np.uint64, np.float32, np.float64, np.bool_):
    if np.issubdtype(dtype, np.integer):
        info = np.iinfo(dtype)
        palette = [info.min, info.max-1, info.max]
    else:
        palette = [False, True] if dtype is np.bool_ else [-1., 0., 2.]
    for values in product(palette, repeat=3):
        scores = np.array([values], dtype=dtype)
        for gains in [(0, 1, 2), (2, 0, 0), (2, 2, 1)]:
            for k in [1, 2, 3]:
                actual = [dcg_score([gains], scores, k=k), ndcg_score([gains], scores, k=k)]
                expected = dcg_reference(gains, values, k)
                ideal = dcg_reference(gains, gains, k)
                np.testing.assert_allclose(actual, [expected, expected / ideal],
                                           rtol=3e-15, atol=1e-15)
                checks += 2
        for labels in product([0, 1], repeat=3):
            actual = lrap([labels], scores)
            # SciPy rankdata preserves float32 for floating-point scores.
            tolerance = 2 * np.finfo(np.float32).eps if dtype is np.float32 else 1e-15
            np.testing.assert_allclose(actual, lrap_reference(labels, values), rtol=tolerance)
            checks += 1
print(checks, "public metric results matched permutation averages or direct counts.")

values = [(0, 1, 1), (1, 0, 2), (2, 2, 0)]
scores = np.asarray(values, dtype=np.uint8)
labels = [(0, 1, 0), (1, 0, 0), (0, 0, 1)]
weights = [2, 3, 1]
expected = np.average([lrap_reference(y, v) for y, v in zip(labels, values)], weights=weights)
np.testing.assert_allclose(lrap(csr_array(labels), scores, sample_weight=weights), expected)
for func in (dcg_score, ndcg_score):
    per_query = [dcg_reference(y, v, 2) for y, v in zip(labels, values)]
    # Each query has one relevant label, so its ideal gain at k=2 is one.
    np.testing.assert_allclose(func(labels, scores, sample_weight=weights, k=2),
                               np.average(per_query, weights=weights))
print("Weighted multi-query aggregation and sparse LRAP labels passed.")
