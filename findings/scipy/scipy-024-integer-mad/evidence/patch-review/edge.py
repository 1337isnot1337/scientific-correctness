"""Preserve scalar and empty MAD reductions, and execute JAX-compiled calls."""

from importlib import import_module
import sys
import warnings

import numpy as np
from scipy.stats import median_abs_deviation as mad


if __name__ == "__main__":
    name = sys.argv[1]
    if name == "marray":
        from marray import masked_namespace

        xp = masked_namespace(np)
    else:
        xp = import_module(
            {
                "numpy": "numpy",
                "strict": "array_api_strict",
                "jax": "jax.numpy",
                "torch": "torch",
            }[name]
        )
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        for shape, axis, want in [
            ((0,), 0, np.nan),
            ((1, 0), 1, [np.nan]),
            ((0, 3), 1, []),
            ((0,), None, np.nan),
            ((), 0, 0.0),
            ((), None, 0.0),
        ]:
            arr = xp.asarray(np.zeros(shape, dtype=np.int32), dtype=xp.int32)
            got = mad(arr, axis=axis)
            if name == "marray":
                got = got.data
            np.testing.assert_equal(np.asarray(got), want)
    print(name, "six empty/scalar reductions passed")
    if name == "jax":
        import jax

        a = xp.asarray([2**30 + x for x in (0, 3, 4, 9)], dtype=xp.int32)
        np.testing.assert_equal(float(jax.jit(mad)(a)), 2.0)
        print("JAX compiled MAD passed; x64 enabled:", jax.config.x64_enabled)
