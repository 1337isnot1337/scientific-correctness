"""Independent normal-range and overflow controls for the public Array API endpoint."""

import importlib
import sys
import numpy as np
from scipy.spatial.distance import canberra
from check import exact

name = sys.argv[1]
xp = importlib.import_module(
    {
        "numpy": "numpy",
        "strict": "array_api_strict",
        "torch": "torch",
        "jax": "jax.numpy",
    }[name]
)
for kind in ("float32", "float64"):
    dtype = getattr(xp, kind)
    typ = np.dtype(kind).type
    large = typ(np.finfo(typ).max)
    close = np.nextafter(large, typ(0))
    low = typ(np.finfo(typ).tiny)
    root = typ(large * 0.25)
    x = np.array(
        [[large, large], [-large, root], [large, low], [low, 2 * low], [7.0, -13.0]],
        dtype=typ,
    )
    y = np.array(
        [[close, -large], [large, 2 * root], [0.0, low], [2 * low, -low], [5.0, -19.0]],
        dtype=typ,
    )
    w = np.array(
        [[0.5, 1.0], [0.0, 3.0], [1.0, 0.0], [8 * low, 2 * low], [0.125, 11.0]],
        dtype=typ,
    )
    for weighted in (False, True):
        args = (xp.asarray(x, dtype=dtype), xp.asarray(y, dtype=dtype))
        kw = {"w": xp.asarray(w, dtype=dtype)} if weighted else {}
        out = canberra(*args, **kw)
        ref = [
            exact(i, j, k) for i, j, k in zip(x, y, w if weighted else np.ones_like(w))
        ]
        observed = np.asarray(out)
        np.testing.assert_allclose(
            observed, ref, atol=0, rtol=5 * np.finfo(observed.dtype).eps
        )
        print(
            name,
            kind,
            "weighted" if weighted else "unit",
            len(ref),
            "exact-reference results",
            out.dtype,
        )
        if name == "jax":
            import jax

            compiled = jax.jit(canberra)(*args, **kw)
            np.testing.assert_allclose(
                np.asarray(compiled), ref, atol=0, rtol=5 * np.finfo(observed.dtype).eps
            )
