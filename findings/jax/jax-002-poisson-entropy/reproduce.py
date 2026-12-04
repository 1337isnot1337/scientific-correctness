import math

import jax
import jaxlib
import numpy as np
from jax.scipy.stats import poisson


jax.config.update("jax_enable_x64", True)
print(f"JAX {jax.__version__}, jaxlib {jaxlib.__version__}, {jax.default_backend()}")
gradient = jax.grad(poisson.entropy)
jit_entropy = jax.jit(poisson.entropy)
jit_gradient = jax.jit(gradient)
for dtype in (np.float32, np.float64):
    info = np.finfo(dtype)
    mu_value = dtype(info.max / 4)
    mu_gradient = dtype(info.max / 32)
    expected_value = (math.log(2 * math.pi) + 1 + math.log(float(mu_value))) / 2
    expected_gradient = 0.5 / float(mu_gradient)
    assert expected_gradient > info.tiny
    print(f"{dtype.__name__} entropy(mu={float(mu_value):.17g}): "
          f"JAX={float(poisson.entropy(mu_value)):.17g}, "
          f"JIT={float(jit_entropy(mu_value)):.17g}, "
          f"reference={expected_value:.17g}")
    print(f"{dtype.__name__} gradient(mu={float(mu_gradient):.17g}): "
          f"JAX={float(gradient(mu_gradient)):.17g}, "
          f"JIT={float(jit_gradient(mu_gradient)):.17g}, "
          f"reference={expected_gradient:.17g}")
