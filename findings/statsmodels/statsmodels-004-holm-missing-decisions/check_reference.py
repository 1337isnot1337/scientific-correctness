from itertools import product

import numpy as np
from statsmodels.stats.multitest import multipletests

from reproduce import reference

rng = np.random.default_rng(3187)
checks = 0
for method, alpha in product(("holm", "holm-sidak"), (0.001, 0.05, 0.2, 1e-16)):
    cases = [[], [np.nan], [0.0, np.nan, 0.0], [np.nan, np.nan]]
    for i in range(44):
        n = i % 19 + 1
        high = 0.98 if i % 2 else alpha / (n * 2)
        pvalues = rng.uniform(0, high, size=n)
        pvalues[rng.random(n) < 0.4] = np.nan
        cases.append(pvalues)
    for values in cases:
        sorted_values = np.sort(values)
        for data, expected_order, flags in (
            (values, values, {}),
            (values, sorted_values, {"returnsorted": True}),
            (sorted_values, sorted_values, {"is_sorted": True}),
        ):
            expected_reject, expected_adjusted = reference(expected_order, alpha, method)
            observed_reject, observed_adjusted, _, _ = multipletests(
                data, alpha=alpha, method=method, **flags
            )
            np.testing.assert_array_equal(observed_reject, expected_reject)
            np.testing.assert_allclose(observed_adjusted, expected_adjusted,
                                       rtol=1e-13, atol=0, equal_nan=True)
            checks += 1

print(f"{checks} decisions and adjusted p-value arrays matched Decimal references.")
print("Tested empty and all-NaN inputs, varying alpha, and all result orderings.")
