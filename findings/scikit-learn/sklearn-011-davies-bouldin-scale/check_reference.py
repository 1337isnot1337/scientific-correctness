"""Compare public calls with exact rationals and check originally degenerate inputs."""

from decimal import Decimal, localcontext
from itertools import product
from math import isclose

import array_api_strict as strict
import numpy as np
from sklearn import config_context
from sklearn.metrics import davies_bouldin_score as score

from reproduce import reference_1d


def reference_2d(values, labels):
    with localcontext() as context:
        context.prec = 80

        def distance(p, q):
            return sum((a - b) ** 2 for a, b in zip(p, q)).sqrt()

        points = [tuple(Decimal.from_float(float(x)) for x in row) for row in values]
        groups = [
            [p for p, label in zip(points, labels) if label == k]
            for k in sorted(set(labels))
        ]
        means = [tuple(sum(a) / len(group) for a in zip(*group)) for group in groups]
        spreads = [
            sum(distance(p, m) for p in group) / len(group)
            for group, m in zip(groups, means)
        ]
        return sum(
            max(
                (
                    (spreads[i] + spreads[j]) / distance(p, q)
                    for j, q in enumerate(means)
                    if p != q
                ),
                default=Decimal(0),
            )
            for i, p in enumerate(means)
        ) / len(groups)


def check_case(values, labels, expected):
    global total, failures
    actual = score(values, labels)
    total += 1
    if not isclose(actual, float(expected), rel_tol=5e-13, abs_tol=0):
        failures += 1
        if failures < 3:
            print("  mismatch", actual, "reference", float(expected))


def finish(description):
    global total, failures, all_failures
    print(f"{description}: {total - failures}/{total} matched")
    all_failures += failures
    total, failures = 0, 0


if __name__ == "__main__":
    total = failures = all_failures = 0
    rng = np.random.default_rng(4202)
    for dtype, exponent in product((np.float32, np.float64), (-30, 0, 30)):
        for _ in range(20):
            labels = np.array([0, 0, 1, 1, 1, 2, 2, 2, 2])
            values = np.ldexp(
                rng.integers(-50, 51, size=len(labels)).astype(dtype), exponent
            )
            order = rng.permutation(len(values))
            check_case(values[order, None], labels[order], reference_1d(values, labels))
    finish("Three clusters, exact rational reference")
    for exponent in (-500, -30, 0, 30, 500):
        for _ in range(8):
            labels = np.repeat([0, 1, 2], [2, 4, 5])
            values = np.ldexp(
                rng.integers(-30, 31, size=(len(labels), 2)).astype(float), exponent
            )
            check_case(values, labels, reference_2d(values, labels))
    finish("Two-dimensional Euclidean distances, 80-digit decimal reference")

    for dtype, size, dim in product(
        (np.float32, np.float64), (2, 3, 7, 11, 17), (1, 2, 3, 8)
    ):
        for i in range(6):
            centers = rng.normal(size=(2, dim)).astype(dtype)
            if i % 2:
                centers[1] = centers[0]
            labels = np.repeat([0, 1], [size, size + 2])
            check_case(centers[labels], labels, 0)
    finish("Constant clusters in one to eight dimensions")
    for dtype, size, dim in product(
        (np.float32, np.float64), (2, 3, 7, 11, 17), (1, 2, 3, 8)
    ):
        for _ in range(6):
            values = rng.normal(size=(size, dim)).astype(dtype)
            check_case(
                np.vstack([values, values[rng.permutation(size)]]),
                np.repeat([0, 1], size),
                0,
            )
    finish("Coincident centroids from permuted samples")
    for dtype in (strict.float32, strict.float64):
        for values, labels in [
            ([0, 1e-9, 3e-9, 4e-9], [0, 0, 1, 1]),
            ([0, 1e-9, 3e-9, 4e-9], [0, 1, 0, 1]),
            ([-1, 1, -1, 1], [0, 0, 1, 1]),
            ([0, 0, 3, 3], [0, 0, 1, 1]),
        ]:
            X = strict.asarray(values, dtype=dtype)
            reference = reference_1d([float(X[i]) for i in range(len(values))], labels)
            with config_context(array_api_dispatch=True):
                check_case(X[:, None], strict.asarray(labels), reference)
    finish("Array API strict on CPU")
    raise SystemExit(bool(all_failures))
