"""CPU backend arithmetic control, independent of the #94 overflow correction."""

import numpy as np
import jax.numpy as xp
from scipy.spatial.distance import canberra

for kind in ("float32", "float64"):
    dt = getattr(xp, kind)
    t = np.finfo(kind).tiny
    x = xp.asarray([t, 2 * t], dtype=dt)
    y = xp.asarray([2 * t, -t], dtype=dt)
    w = xp.asarray([t, 2 * t], dtype=dt)
    print(
        kind,
        "tiny/3:",
        float(xp.asarray(t, dtype=dt) / xp.asarray(3.0, dtype=dt)),
        "Canberra/tiny:",
        float(canberra(x, y, w=w) / xp.asarray(t, dtype=dt)),
        "exact ratio:",
        7 / 3,
    )
