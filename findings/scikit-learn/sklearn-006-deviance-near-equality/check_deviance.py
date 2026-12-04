from decimal import Decimal
from itertools import product

import array_api_strict as strict
import numpy as np
from reproduce import deviance_reference
from sklearn import config_context
from sklearn.metrics import mean_gamma_deviance, mean_poisson_deviance

METRICS = [(1, mean_poisson_deviance), (2, mean_gamma_deviance)]


def check_metric_values(dtype, backend):
    relative_steps = [
        -0.8,
        -0.5,
        -0.126,
        -0.125,
        -0.124,
        0,
        0.124,
        0.125,
        0.126,
        0.5,
        2,
    ]
    for power_of_two in range(3, 25 if dtype is np.float32 else 54):
        relative_steps.extend((-(2.0**-power_of_two), 2.0**-power_of_two))
    scales = [1e-12, 1, 1e12] if dtype is np.float32 else [1e-250, 1, 1e250]
    rtol = 2e-5 if dtype is np.float32 else 5e-14
    backend_dtype = getattr(backend, dtype.__name__)
    worst = 0
    count = 0
    for scale, step, (power, metric) in product(scales, relative_steps, METRICS):
        fit = dtype(scale)
        observed = dtype(scale * (1 + step))
        reference = float(deviance_reference(observed, fit, power))
        actual = metric(
            backend.asarray([observed], dtype=backend_dtype),
            backend.asarray([fit], dtype=backend_dtype),
        )
        np.testing.assert_allclose(actual, reference, atol=0, rtol=rtol)
        if reference:
            worst = max(worst, abs(actual / reference - 1))
        count += 1
    return count, worst


def check_weighted_values(backend):
    predicted = [1.0, 10.0, 1.0]
    for power, metric in METRICS:
        observed = [1.0 + 2.0**-30, 0.0 if power == 1 else 1.0, 1.0 - 2.0**-30]
        weights = [8, 1, 2]
        reference = sum(
            Decimal(w) * deviance_reference(y, fit, power)
            for w, y, fit in zip(weights, observed, predicted, strict=True)
        ) / sum(weights)
        actual = metric(
            backend.asarray(observed),
            backend.asarray(predicted),
            sample_weight=backend.asarray(weights),
        )
        np.testing.assert_allclose(actual, float(reference), atol=0, rtol=5e-14)
    return len(METRICS)


for backend in [np, strict]:
    with config_context(array_api_dispatch=backend is strict):
        for dtype in [np.float32, np.float64]:
            count, worst = check_metric_values(dtype, backend)
            print(
                f"{backend.__name__} {dtype.__name__}: {count} cases, "
                f"max relative error {worst:.3g}"
            )
        count = check_weighted_values(backend)
        print(f"{backend.__name__}: {count} weighted cases")
