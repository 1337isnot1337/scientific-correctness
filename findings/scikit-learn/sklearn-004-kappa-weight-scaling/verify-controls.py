from contextlib import nullcontext
import warnings

import array_api_strict as strict
import numpy as np
from sklearn import config_context
from sklearn.metrics import cohen_kappa_score
from sklearn.exceptions import UndefinedMetricWarning
from reproduce import exact_kappa

rng = np.random.default_rng(84040)
for xp in (np, strict):
    ctx = config_context(array_api_dispatch=True) if xp is strict else nullcontext()
    checks = 0
    max_error = 0.0
    with ctx, warnings.catch_warnings():
        warnings.simplefilter("error", RuntimeWarning)
        warnings.simplefilter("error", UndefinedMetricWarning)
        for _ in range(5):
            first = list(range(3)) * 3
            second = rng.permutation(first).tolist()
            base = rng.integers(1, 7, len(first)).tolist()
            for exp in (-1010, -600, -100, 0, 100, 600, 1010):
                w = np.ldexp(np.array(base, dtype=float), exp)
                a, b, weights = xp.asarray(first), xp.asarray(second), xp.asarray(w)
                for mode in [None] if xp is strict else [None, "linear", "quadratic"]:
                    ref = float(exact_kappa(first, second, w, mode))
                    for labels1, labels2 in [(a, b), (b, a)]:
                        value = cohen_kappa_score(
                            labels1, labels2, weights=mode, sample_weight=weights
                        )
                        err = abs(value - ref)
                        assert err < 3e-15, (xp.__name__, exp, mode, value, ref)
                        max_error = max(max_error, err)
                        checks += 1
        for first, second, weights in [
            ([0, 0, 1], [0, 1, 1], [2.0**480, 2.0**-700, 2.0**-700]),
            ([0, 1, 1], [0, 1, 0], [1.0, 1.0, 0.0]),
            ([0, 0, 1], [0, 1, 1], [3.0, -4.0, 2.0]),
        ]:
            ref = float(exact_kappa(first, second, weights))
            a, b, w = map(xp.asarray, (first, second, weights))
            value = cohen_kappa_score(a, b, sample_weight=w)
            err = abs(value - ref)
            assert err < 3e-15, (xp.__name__, value, ref)
            max_error = max(max_error, err)
            checks += 1
    print(
        xp.__name__, checks, "rational comparisons; maximum absolute error", max_error
    )
