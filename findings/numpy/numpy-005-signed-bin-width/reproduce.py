from fractions import Fraction

import numpy as np

if __name__ == "__main__":
    print("NumPy", np.__version__, np.version.git_revision)
    for dtype, lo, hi in [
        (np.int8, -100, 100),
        (np.int16, -30000, 30000),
        (np.int64, -(2**63), 2**63 - 1),
        (np.int64, 2**62, 2**62 + 1),
    ]:
        edges = np.array([lo, hi], dtype=dtype)
        counts, _ = np.histogram(edges, bins=edges)
        one, _ = np.histogram(edges, bins=edges, density=True)
        multi, _ = np.histogramdd(edges[:, None], bins=(edges,), density=True)
        expected = Fraction(1, hi - lo)
        print(
            dtype.__name__,
            [lo, hi],
            "count",
            int(counts[0]),
            "histogram",
            float(one[0]),
            "histogramdd",
            float(multi[0]),
            "reference",
            str(expected),
            float(expected),
        )
    x = np.array([-100, 100], dtype=np.int8)
    for lo, hi in [(-1, 1), (-100, 100)]:
        y = np.array([lo, hi], dtype=np.int8)
        h2, _, _ = np.histogram2d(x, y, bins=(x, y), density=True)
        ref = Fraction(1, 200 * (hi - lo))
        print(
            "histogram2d",
            (200, hi - lo),
            "observed",
            float(h2[0, 0]),
            "reference",
            str(ref),
            float(ref),
        )
