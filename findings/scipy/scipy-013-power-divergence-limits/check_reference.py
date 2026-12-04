from itertools import product
from math import erfc, log, sqrt
from warnings import catch_warnings, simplefilter

import array_api_strict as strict
import numpy as np
from scipy.stats import chi2_contingency, power_divergence

from reproduce import reference


pairs = [
    ([23, 17], [20, 20]),
    ([31, 69], [50, 50]),
    ([5, 95], [40, 60]),
    ([18, 22], [21, 19]),
    ([2507, 8493], [2500, 8500]),
]
exponents = [
    -0.25, np.nextafter(-0.25, -np.inf), -1e-6, -1e-12,
    -1e-17, 5e-324, 1e-12, 1e-6, 0.25, np.nextafter(0.25, np.inf),
    -1.25, np.nextafter(-1.25, -np.inf), -1. - 2.**-52,
    -1. - 1e-6, -1. + 2.**-52, -1. + 1e-6, -0.75,
    np.nextafter(-0.75, np.inf),
]
# Cache independent statistics so both backends use the same reference.
targets = [[reference(obs, exp, exponent) for exponent in exponents]
           for obs, exp in pairs]

for xp, name in product((np, strict), ("float32", "float64")):
    dtype = getattr(xp, name)
    tolerance = 2e-4 if name == "float32" else 2e-11
    checked = 0
    for (obs, exp), row in zip(pairs, targets):
        close_counts = obs[0] == 2507
        obs = xp.asarray(obs, dtype=dtype)
        exp = xp.asarray(exp, dtype=dtype)
        for exponent, expected in zip(exponents, row):
            # The close-count stress case targets the new branch. Outside it,
            # ordinary tables still exercise both sides of each branch boundary.
            if close_counts and min(abs(exponent), abs(exponent + 1)) > 0.25:
                continue
            result = power_divergence(obs, exp, lambda_=float(exponent))
            np.testing.assert_allclose(np.asarray(result.statistic), expected,
                                       rtol=tolerance)
            np.testing.assert_allclose(float(np.asarray(result.pvalue)),
                                       erfc(sqrt(expected / 2)), rtol=tolerance,
                                       atol=3 * np.finfo(name).eps)
            checked += 1
    print(f"{xp.__name__} {name}: {checked} comparisons passed")

for exponent in [1e-15, -1 + 2.**-52, -1 - 2.**-52]:
    near_equal = reference([600002, 599998], [600000, 600000], exponent)
    result = power_divergence([600002, 599998], [600000, 600000],
                              lambda_=exponent)
    np.testing.assert_allclose(result.statistic, near_equal, rtol=1e-9)

    test = chi2_contingency([[23, 17], [17, 23]], correction=False,
                            lambda_=exponent)
    target = reference([23, 17, 17, 23], [20] * 4, exponent)
    np.testing.assert_allclose([test.statistic, test.pvalue],
                               [target, erfc(sqrt(target / 2))], rtol=1e-13)

obs = [[23, np.nan, 17], [17, np.nan, 23]]
exp = [[20, np.nan, 20], [20, np.nan, 20]]
result = power_divergence(obs, exp, axis=1, keepdims=True, nan_policy="omit",
                          lambda_=-1 - 2.**-52)
assert result.statistic.shape == (2, 1)
np.testing.assert_allclose(result.statistic, reference([23, 17], [20, 20],
                                                       -1 - 2.**-52), rtol=1e-13)

obs, exp = [23, 17], [20, 20.00000001]
for exponent in (-1 + 1e-10, -1 - 1e-10):
    target = reference(obs, exp, exponent)
    result = power_divergence(obs, exp, lambda_=exponent)
    np.testing.assert_allclose(result.statistic, target, rtol=1e-13)

with catch_warnings():
    simplefilter("ignore", RuntimeWarning)
    for dtype in (np.float32, np.float64):
        obs = np.array([0, 40], dtype=dtype)
        exp = np.array([20, 20], dtype=dtype)
        result = power_divergence(obs, exp, lambda_=5e-324)
        np.testing.assert_allclose(result.statistic, 80 * log(2), rtol=1e-6)
        result = power_divergence(obs, exp, lambda_=-1 + 2.**-52)
        assert np.isnan(result.statistic)

print("Near-equal counts, contingency tables, NaN omission and shapes,")
print("slightly unequal totals, and zero observed counts also passed.")
