"""Optional CPU Array API checks. Use SCIPY_ARRAY_API=1 and JAX_ENABLE_X64=1."""

import numpy as np
import scipy
from scipy.stats import median_abs_deviation as mad

import array_api_compat.numpy as np_compat
import array_api_strict as strict
import jax
import jax.numpy as jnp
import marray
import torch

from verify import reference


def test(label, data, expected):
    try:
        value = mad(data)
    except (TypeError, ValueError, NotImplementedError) as error:
        print(f"{label}: {type(error).__name__}: {error}")
        return
    if hasattr(value, "mask"):
        assert not bool(value.mask)
        value = value.data
    actual = float(value)
    print(f"{label}: observed={actual}, reference={float(expected)}, "
          f"{'MATCH' if actual == float(expected) else 'MISMATCH'}")


if __name__ == "__main__":
    origin = 1_796_428_800_000_000_000
    masked = marray.masked_namespace(np_compat)
    print("SciPy", scipy.__version__, scipy.version.git_revision,
          "| NumPy", np.__version__, "| JAX", jax.__version__, jax.devices()[0].platform,
          "x64", jax.config.x64_enabled, "| marray", marray.__version__,
          "| array-api-strict", strict.__version__, "| PyTorch", torch.__version__)
    for lib, xp in [("JAX CPU", jnp), ("marray NumPy", masked), ("strict", strict)]:
        for label, offsets in [("ordinary control", [0, 1, 2]),
                               ("odd timestamps", [0, 1, 2]),
                               ("even timestamps", [0, 128, 129, 130])]:
            values = offsets if label.startswith("ordinary") else [origin+i for i in offsets]
            test(lib+" "+label, xp.asarray(values, dtype=xp.int64), reference(values))
    values = [origin, origin+1, origin+2, -(2**63)]
    test("masked outlying int64 row", masked.asarray(values, mask=[False]*3+[True]),
         reference(values[:3]))
    for default in (torch.float32, torch.float64):
        torch.set_default_dtype(default)
        for label, vals in [("ordinary", [0,1,2]),
                            ("odd timestamps", [origin,origin+1,origin+2]),
                            ("even timestamps", [origin,origin+128,origin+129,origin+130])]:
            test(f"PyTorch CPU {default} {label}", torch.tensor(vals, dtype=torch.int64),
                 reference(vals))
