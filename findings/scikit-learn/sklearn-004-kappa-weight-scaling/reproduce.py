from fractions import Fraction
from math import ldexp
import warnings

import sklearn
from sklearn.metrics import cohen_kappa_score


def exact_kappa(first, second, sample_weight, weighting=None):
    labels = sorted(set(first) | set(second))
    weights = list(map(Fraction, sample_weight))
    total = sum(weights)
    row = {i: sum(w for a, w in zip(first, weights) if a == i) for i in labels}
    col = {j: sum(w for b, w in zip(second, weights) if b == j) for j in labels}

    def cost(a, b):
        if weighting is None:
            return int(a != b)
        distance = abs(labels.index(a) - labels.index(b))
        return distance if weighting == "linear" else distance**2

    observed = sum(cost(a, b) * w for a, b, w in zip(first, second, weights))
    independent = sum(cost(a, b) * row[a] * col[b] for a in labels for b in labels)
    return 1 - observed * total / independent


if __name__ == "__main__":
    print("scikit-learn", sklearn.__version__)
    datasets = [
        ("binary", [0, 0, 1], [0, 1, 1], [1, 1, 1], [0, -1074, -600, 600]),
        (
            "ordinal",
            [0, 0, 1, 2, 2],
            [0, 1, 1, 0, 2],
            [1, 2, 3, 4, 1],
            [0, -1074, -600, 600],
        ),
        ("rare class", [0, 0, 1], [0, 1, 1], [2.0**480, 2.0**-700, 2.0**-700], [0]),
    ]
    for name, a, b, base, powers in datasets:
        for power in powers:
            w = [ldexp(v, power) for v in base]
            for weighting in (
                [None, "linear", "quadratic"] if name == "ordinal" else [None]
            ):
                expected = exact_kappa(a, b, w, weighting)
                with warnings.catch_warnings(record=True) as caught:
                    warnings.simplefilter("always")
                    value = cohen_kappa_score(a, b, weights=weighting, sample_weight=w)
                print(
                    name,
                    power,
                    weighting,
                    "score",
                    value,
                    "reference",
                    float(expected),
                    "warnings",
                    len(caught),
                )
