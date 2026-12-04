import math

import jax
import jaxlib
import numpy as np
from jax.scipy.stats import poisson
from scipy.stats import poisson as scipy_poisson


print(f"JAX {jax.__version__}, jaxlib {jaxlib.__version__}")
one = np.float32(1)
compiled_cdf = jax.jit(poisson.cdf)
for k in [np.float32(0.5), np.nextafter(one, np.float32(0)), one]:
    expected = math.exp(-1) * sum(
        1 / math.factorial(i) for i in range(math.floor(float(k)) + 1)
    )
    print(f"k={float(k):.17g}, "
          f"JAX={float(poisson.cdf(k, one))}, "
          f"JIT={float(compiled_cdf(k, one))}, "
          f"SciPy={scipy_poisson.cdf(k, one)}, "
          f"reference={expected}")
