"""Check integer median absolute deviations with exact rational order statistics."""

from fractions import Fraction
import platform

import numpy as np
import scipy
from scipy.stats import median_abs_deviation as mad


def middle(values):
    ordered = sorted(values)
    lo, hi = (len(ordered)-1)//2, len(ordered)//2
    return (ordered[lo] + ordered[hi]) / 2


def reference(values):
    samples = [Fraction(int(v)) for v in values]
    center = middle(samples)
    return middle([abs(v-center) for v in samples])


def show(label, actual, exact):
    ref = np.asarray(exact, dtype=np.float64)
    same = np.array_equal(actual, ref)
    print(f"{label}: scipy={np.asarray(actual).tolist()}, reference={ref.tolist()}, "
          f"{'MATCH' if same else 'MISMATCH'}")


if __name__ == "__main__":
    print("Python", platform.python_version(), "NumPy", np.__version__,
          "SciPy", scipy.__version__, scipy.version.git_revision)
    # Unix time at midnight UTC 2026-12-05, counted in nanoseconds.
    origin = int(np.datetime64("2026-12-05T00:00:00", "ns").astype(np.int64))
    print("timestamp origin", origin)
    for label, offsets in [("odd", [0, 1, 2]), ("even fractional MAD", [0, 1]),
                           ("inflated MAD", [0, 128, 129, 130]),
                           ("ties and outlier", [0, 0, 1, 2, 20_000])]:
        ref = reference(offsets)
        show(label+" elapsed time", mad(np.array(offsets)), ref)
        for dtype in [np.int64, np.uint64]:
            data = np.array([origin + k for k in offsets], dtype=dtype)
            show(label+" timestamps "+dtype.__name__, mad(data), ref)

    low, high = -(2**63), 2**63-1
    for label, data in [
        ("full int64 range with central cluster", [low, -1, 0, 1, high]),
        ("full int64 range with positive cluster", [low, high-3, high-2, high-1, high]),
        ("opposite signed extrema", [low, high]),
    ]:
        show(label, mad(np.array(data, dtype=np.int64)), reference(data))
    z = np.array([0, 2**64-4, 2**64-3, 2**64-2, 2**64-1], dtype=np.uint64)
    show("full uint64 range with high cluster", mad(z), reference(z))
    rows = np.array([[origin+i for i in [0, 128, 129, 130]],
                     [origin+i for i in [0, 1, 2, 3]]], dtype=np.int64)
    show("axis 0", mad(rows, axis=0), [reference(col) for col in rows.T])
    show("axis 1, scale 2", mad(rows, axis=1, scale=2), [reference(row)/2 for row in rows])
    show("flattened", mad(rows, axis=None), reference(rows.ravel()))
    show("axis -1, keepdims", mad(rows, axis=-1, keepdims=True),
         [[reference(row)] for row in rows])
    # Check that user-defined centers receive the original coordinates.
    seen = []
    def first(x, axis):
        seen.append(np.array(x, copy=True))
        return np.take(x, 0, axis=axis)
    simple = np.array([origin, origin+1, origin+4], dtype=np.int64)
    show("custom integer origin", mad(simple, center=first), Fraction(1))
    assert any(np.array_equal(x.ravel(), simple) for x in seen)
