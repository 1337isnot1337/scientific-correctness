from contextlib import nullcontext
from itertools import product

import array_api_strict as strict
import numpy as np
from sklearn import config_context
from sklearn.metrics import matthews_corrcoef

from reproduce import reference


def inputs():
    # Compare every two-by-two table with these cell weights, including zero margins.
    for cells in product([0.0, 2.0**-54, 1.0], repeat=4):
        if any(cells):
            yield [0, 0, 1, 1], [0, 1, 0, 1], cells
    rng = np.random.default_rng(4182)
    for classes in [2, 3, 7]:
        for _ in range(10):
            true = rng.integers(0, classes, 15).tolist()
            pred = rng.integers(0, classes, 15).tolist()
            exponents = rng.integers(-90, 21, 15)
            for shift in [-600, 0, 600]:
                weights = np.ldexp(np.ones(15), exponents + shift).tolist()
                yield true, pred, weights
                yield pred, true, weights
    for large, small in [
        (1.0, 2.0**-800),
        (2.0**600, 2.0**-600),
        (2.0**-1074, 2.0**-1074),
    ]:
        yield [0, 1], [0, 1], [large, small]
        yield [0, 1], [1, 0], [large, small]
    for pred in ([0, 1], [1, 0]):
        yield [0, 1], pred, [1e308, 1e308]
    yield [0, 0, 1, 1], [0, 1, 0, 1], [3.0, -0.25, 0.25, 1.0]


if __name__ == "__main__":
    data = [(t, p, w, reference(t, p, w)) for t, p, w in inputs()]
    for xp in (np, strict):
        errors = []
        ctx = config_context(array_api_dispatch=True) if xp is strict else nullcontext()
        with ctx:
            for truth, prediction, weights, expected in data:
                args = [xp.asarray(v) for v in (truth, prediction, weights)]
                actual = matthews_corrcoef(args[0], args[1], sample_weight=args[2])
                error = abs(actual - expected)
                assert error < 3e-14, (
                    xp.__name__,
                    truth,
                    prediction,
                    weights,
                    actual,
                    expected,
                )
                errors.append(error)
        print(
            xp.__name__, len(errors), "comparisons; maximum absolute error", max(errors)
        )
