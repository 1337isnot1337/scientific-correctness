from itertools import product

import array_api_strict as strict
import numpy as np
from reproduce import stouffer_reference
from scipy.stats import combine_pvalues

for backend in (np, strict):
    checked = 0
    for dtype, exponent in [("float32", 120), ("float64", 1020)]:
        dtype_backend = getattr(backend, dtype)
        dtype_numpy = getattr(np, dtype)
        p = np.asarray([0.01, 0.05, 0.4, 0.9], dtype=dtype_numpy)
        exponents = [-exponent, -exponent // 2, 0, exponent // 2, exponent]
        weights = ([1, 2, 4, 8], [0, -2, 4, 0], [-1, 1, 4, -8])
        base_weights = [base for base, _ in product(weights, exponents)]
        scaled_weights = np.array(
            [
                np.ldexp(np.array(base, dtype=dtype_numpy), power)
                for base, power in product(weights, exponents)
            ]
        )
        probabilities = np.broadcast_to(p, scaled_weights.shape)
        exact = np.array([stouffer_reference(p, base) for base in base_weights]).T
        rtol = 5e-6 if dtype == "float32" else 2e-14
        for axis in (0, 1, -1, None):
            if axis is None:
                p_input = p[None, :]
                w_input = scaled_weights[0:1, :]
                reference = exact[:, 0]
            elif axis == 0:
                p_input, w_input = probabilities.T, scaled_weights.T
                reference = exact
            else:
                p_input, w_input = probabilities, scaled_weights
                reference = exact
            result = combine_pvalues(
                backend.asarray(p_input, dtype=dtype_backend),
                method="stouffer",
                weights=backend.asarray(w_input, dtype=dtype_backend),
                axis=axis,
            )
            np.testing.assert_allclose(
                [np.asarray(result.statistic), np.asarray(result.pvalue)],
                reference,
                rtol=rtol,
                atol=0,
            )
            checked += reference[0].size
    print(
        f"{backend.__name__}: {checked} comparisons with the standard-library reference"
    )

for probabilities, weights, kwargs in [
    ([0.01, np.nan, 0.05], [2.0**600, 2.0**800, 2.0**601], {"nan_policy": "omit"}),
    (
        np.ma.array([0.01, 0.4, 0.05], mask=[0, 1, 0]),
        [2.0**600, 2.0**800, 2.0**601],
        {},
    ),
    (
        [0.01, 0.4, 0.05],
        np.ma.array([2.0**600, 2.0**800, 2.0**601], mask=[0, 1, 0]),
        {},
    ),
]:
    exact = stouffer_reference([0.01, 0.05], [1, 2])
    result = combine_pvalues(
        probabilities, method="stouffer", weights=weights, **kwargs
    )
    np.testing.assert_allclose([result.statistic, result.pvalue], exact, rtol=2e-14)
print(
    "NumPy: NaN omission, masked p-value, and masked weight agree with deleting the pair"
)
