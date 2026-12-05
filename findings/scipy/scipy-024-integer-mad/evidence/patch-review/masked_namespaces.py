"""Compare masked Array API dispatch away from the NumPy namespace."""

from importlib import import_module
import sys
import marray
from scipy._lib._array_api import array_namespace
from scipy.stats import median_abs_deviation as mad

name = sys.argv[1]
raw = import_module(
    dict(torch="torch", strict="array_api_strict", jax="jax.numpy")[name]
)
xp = marray.masked_namespace(array_namespace(raw.asarray([1], dtype=raw.int64)))
for t in ("int64", "uint64", "int32"):
    b = 2**30 if t == "int32" else 2**60
    a = xp.asarray(
        [b + q for q in (1, 3, 5, 7, 9)],
        dtype=getattr(xp, t),
        mask=[True, True, True, False, False],
    )
    try:
        result = mad(a)
        print(name, t, "observed", result, "reference", 1)
    except Exception as e:
        print(name, t, type(e).__name__, str(e).split(". ")[0])
