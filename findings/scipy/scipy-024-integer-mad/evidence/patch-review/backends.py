"""Check supported integer-array namespaces with the exact MAD reference."""

from importlib import import_module, metadata
import sys

import numpy as np
from scipy.stats import median_abs_deviation as mad
from reference import reference


def near(a, b):
    return np.isclose(float(a), b, rtol=3 * np.finfo(np.asarray(a).dtype).eps, atol=0)


def check_backend(name):
    xp = import_module(
        {
            "numpy": "numpy",
            "strict": "array_api_strict",
            "jax": "jax.numpy",
            "torch": "torch",
        }[name]
    )
    print(
        name,
        metadata.version(
            {
                "numpy": "numpy",
                "strict": "array-api-strict",
                "jax": "jax",
                "torch": "torch",
            }[name]
        ),
    )
    failed = 0
    total = 0
    for dtype in ["int64", "uint64", "int32", "uint32"]:
        info = np.iinfo(dtype)
        lo = int(info.min)
        hi = int(info.max)
        cases = [
            [lo, lo + 1, lo + 2],
            [hi, hi - 1, hi - 2],
            [hi, lo, lo + 3, lo + 7, lo + 8],
            [lo, hi, hi - 3, hi - 7, hi - 8],
            [hi, lo, hi - 1, lo + 1],
            [lo, lo + 3, lo + 8, lo + 9],
            [hi, hi, hi - 1, lo + 2, lo + 3, lo + 5, hi - 3],
        ]
        errors = []
        for xs in cases:
            total += 1
            try:
                out = mad(xp.asarray(xs, dtype=getattr(xp, dtype)))
                if not near(out, reference(xs)):
                    errors.append((xs, float(out), reference(xs)))
            except Exception as exc:
                errors.append((type(exc).__name__, str(exc)[:105]))
        print(dtype, len(cases) - len(errors), "of", len(cases), "matched", errors[:1])
        failed += len(errors)
    if failed:
        raise AssertionError(f"{failed} of {total} backend cases differed")


def check_marray():
    from marray import masked_namespace

    xp = masked_namespace(np)
    print("marray", metadata.version("marray"), "over NumPy", np.__version__)
    rows = [
        [2**60 + v for v in [0, 3, 5, 7, 9]],
        [-(2**60) + v for v in [-1, 3, 9, 10, 18]],
    ]
    checks = 0
    for mask in (
        [[1, 1, 1, 0, 0], [0, 1, 0, 1, 0]],
        [[1, 0, 0, 0, 1], [0, 1, 1, 1, 1]],
        [[1, 1, 1, 1, 1], [1, 1, 0, 0, 0]],
    ):
        a = xp.asarray(rows, mask=mask, dtype=xp.int64)
        y = mad(a, axis=1)
        for i in range(len(rows)):
            observed = y[i]
            vals = [x for x, omit in zip(rows[i], mask[i]) if not omit]
            if vals:
                assert not observed.mask
                assert float(observed.data) == reference(vals), (
                    vals,
                    observed,
                    reference(vals),
                )
            else:
                assert observed.mask
            checks += 1
    high = int(np.iinfo(np.int64).max)
    for data in [
        [high, high - 1, high - 2, high - 3, 0],
        [0, high, high, high - 2, high - 4],
    ]:
        a = xp.asarray(data, mask=[False, True, False, False, True], dtype=xp.int64)
        y = mad(a)
        assert not y.mask and float(y.data) == reference([data[j] for j in (0, 2, 3)])
        checks += 1
    print(checks, "masked high-origin row reductions matched")


if __name__ == "__main__":
    name = sys.argv[1]
    if name == "marray":
        check_marray()
    else:
        check_backend(name)
