"""Compare SciPy's power mean with a high-precision Decimal reference."""
from decimal import Decimal, localcontext
import platform
import numpy as np
import scipy
from scipy import stats

print("Python", platform.python_version(), "NumPy", np.__version__, "SciPy", scipy.__version__)
with localcontext() as ctx:
    ctx.prec = 100
    for values, p in [([3., 4.], 2), ([1e200, 1e200], 2), ([1e200, 2e200], 2),
                      ([1., 2., 4.], 600), ([0.001, 0.002], -150)]:
        inputs = [Decimal.from_float(x) for x in values]
        exact = (sum(x**p for x in inputs)/len(values))**(Decimal(1)/p)
        with np.errstate(over="ignore", under="ignore", divide="ignore", invalid="ignore"):
            observed = stats.pmean(values, p)
        print(f"{values}, p={p}: {observed:.16g}, reference {float(exact):.16g}")

# Only the first observation has positive weight. Its power mean is itself.
for values, p in [([1e-100, 1e100], 2), ([1e100, 1e-100], -2)]:
    with np.errstate(over="ignore", under="ignore", divide="ignore", invalid="ignore"):
        observed = stats.pmean(values, p, weights=[1, 0])
    print(f"{values}, p={p}, weights=[1, 0]: {observed:.16g}, reference {values[0]:.16g}")
