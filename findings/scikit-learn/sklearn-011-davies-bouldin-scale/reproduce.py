"""Run with the release, unmodified development build, or patched build."""

from fractions import Fraction
import warnings

import numpy as np
import sklearn
from sklearn.metrics import davies_bouldin_score


def reference_1d(values, labels):
    groups = [
        [Fraction(float(x)) for x, label in zip(values, labels) if label == k]
        for k in sorted(set(labels))
    ]
    means = [sum(group) / len(group) for group in groups]
    scatters = [
        sum(abs(x - mean) for x in group) / len(group)
        for group, mean in zip(groups, means)
    ]
    worst = [
        max(
            (
                (scatters[i] + scatters[j]) / abs(a - b)
                for j, b in enumerate(means)
                if b != a
            ),
            default=Fraction(0),
        )
        for i, a in enumerate(means)
    ]
    return sum(worst) / len(worst)


if __name__ == "__main__":
    print(f"scikit-learn {sklearn.__version__}, NumPy {np.__version__}")
    compact, interleaved = (0, 0, 1, 1), (0, 1, 0, 1)
    x = np.array([0.0, 1.0, 3.0, 4.0])
    step = 2.0**-30
    cases = [
        (f"{name}, scale {scale:g}", x * scale, labels)
        for scale in (1, 1e-9, 1e-180, 1e180)
        for name, labels in (("adjacent", compact), ("interleaved", interleaved))
    ]
    cases += [
        ("narrow clusters", [0, step, 1, 1 + step], compact),
        ("nearby centers", [-1, 1, -1 + step, 1 + step], compact),
        ("constant clusters", [1, 1, 4, 4], compact),
        ("coincident centers", [-1, 1, -1, 1], compact),
    ]
    for name, values, labels in cases:
        with warnings.catch_warnings(record=True) as caught:
            warnings.simplefilter("always", RuntimeWarning)
            score = davies_bouldin_score(np.asarray(values)[:, None], labels)
        expected = float(reference_1d(values, labels))
        print(
            f"{name:30s} actual={score:.17g}  reference={expected:.17g}"
            f"  runtime_warnings={sum(w.category is RuntimeWarning for w in caught)}"
        )
