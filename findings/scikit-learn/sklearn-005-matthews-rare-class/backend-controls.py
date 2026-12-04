import sys
from sklearn import config_context
from sklearn.metrics import matthews_corrcoef

from reproduce import reference

if sys.argv[1] == "torch":
    import torch as xp

    dtype = xp.float64
    print("PyTorch", xp.__version__)
else:
    import jax

    jax.config.update("jax_enable_x64", True)
    import jax.numpy as xp

    dtype = xp.float64
    print("JAX", jax.__version__)
with config_context(array_api_dispatch=True):
    for truth, pred, w in [
        ([0, 1], [0, 1], [1.0, 2.0**-54]),
        ([0, 1], [1, 0], [1.0, 2.0**-54]),
        ([0, 0, 1], [0, 1, 1], [1.0, 2.0**-54, 2.0**-54]),
        ([0, 1, 2], [0, 2, 1], [1.0, 2.0**-54, 2.0**-54]),
        ([0, 1], [0, 1], [2.0**600, 2.0**-600]),
        ([0, 1], [0, 0], [1.0, 1.0]),
    ]:
        result = matthews_corrcoef(
            xp.asarray(truth),
            xp.asarray(pred),
            sample_weight=xp.asarray(w, dtype=dtype),
        )
        ref = reference(truth, pred, w)
        print("observed", result, "reference", ref)
        assert abs(result - ref) < 1e-14
