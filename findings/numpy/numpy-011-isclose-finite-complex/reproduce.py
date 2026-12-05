from decimal import Decimal, localcontext

import numpy as np


x = complex(1.25e308, 1.25e308)
y = complex(1.4e308, 1.4e308)
rtol, atol = 1e-5, 1e-8

with localcontext() as context:
    context.prec = 90
    sqrt_2 = Decimal(2).sqrt()
    reference_norm = Decimal.from_float(y.real) * sqrt_2
    distance = abs(Decimal.from_float(x.real) - Decimal.from_float(y.real)) * sqrt_2
    threshold = Decimal.from_float(atol) + Decimal.from_float(rtol) * reference_norm

print(f"NumPy {np.__version__}, {np.version.git_revision}")
print(f"reference norm = {reference_norm:.10E}")
print(f"distance = {distance:.10E}; tolerance = {threshold:.10E}")
print(f"reference comparison = {distance <= threshold}")

actual, reference = np.array([x]), np.array([y])
with np.errstate(over="ignore", invalid="ignore"):
    print(f"isclose = {np.isclose(actual, reference)[0]}")
    print(f"allclose = {np.allclose(actual, reference)}")
    try:
        np.testing.assert_allclose(actual, reference, rtol=rtol, atol=atol)
    except AssertionError:
        print("assert_allclose rejects the pair")
    else:
        print("assert_allclose accepts the pair")
    try:
        print(f"scalar isclose = {np.isclose(x, y)}")
    except OverflowError as error:
        print(f"scalar isclose raises {type(error).__name__}: {error}")
