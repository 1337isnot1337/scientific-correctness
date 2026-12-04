from fractions import Fraction

import jax
import jax.numpy as jnp
import jaxlib
import numpy as np


print(f"JAX {jax.__version__}, jaxlib {jaxlib.__version__}, backend {jax.default_backend()}")
for dtype, pair in ((np.float16, [40000, 60000]), (np.float32, [2e38, 3e38])):
    values = np.asarray(pair, dtype=dtype)
    exact = sum(Fraction(float(value)) for value in values) / 2
    expected = dtype(float(exact))
    quantile = jnp.quantile(values, 0.5, method="midpoint")
    median = jnp.median(values)
    print(f"{dtype.__name__}: quantile={quantile}, median={median}, expected={expected}")
