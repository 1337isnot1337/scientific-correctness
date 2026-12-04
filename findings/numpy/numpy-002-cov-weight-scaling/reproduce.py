from statistics import variance
import warnings

import numpy as np


def report(data, analytical_weights, frequencies=None):
    if frequencies is None:
        expected = variance(data)
    else:
        expected = variance(np.repeat(data, frequencies).tolist())
    with warnings.catch_warnings(record=True) as captured:
        warnings.simplefilter("always")
        actual = np.cov(data, aweights=analytical_weights, fweights=frequencies)
    print(f"aweights={analytical_weights} fweights={frequencies}: "
          f"actual={actual} expected={expected}")
    for warning in captured:
        print(f"  {warning.category.__name__}: {warning.message}")


print(f"NumPy {np.__version__}")
for scale in [1.0, 1e-200, 1e200, 1e308]:
    report([1., 3.], [scale, scale])
    report([1., 3.], [scale, scale], [2, 1])
report([0., 1., 3.], [1e308, 1e-200, 1e-200], [0, 2, 1])
