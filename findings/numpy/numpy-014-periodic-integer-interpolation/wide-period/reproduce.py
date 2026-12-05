"""Interpolate exact ticks on an annual cycle, at a seam and at a zero crossing."""
import numpy as np


def show(label, x, xp, fp, period, expected):
    result = np.interp(x, xp, fp, period=period)
    print(label)
    print("  expected", expected)
    assert len(x) == len(expected)
    print("  actual  ", result.tolist())


if __name__ == "__main__":
    print("NumPy", np.__version__, np.version.git_revision)
    t = 10**18 + np.arange(4, dtype=np.int64)
    show("Exact knots", t, t, [0., 1., 2., 3.], 2*10**18, [0., 1., 2., 3.])
    base = 25_000_000_000_000_000
    q = base + np.arange(5, dtype=np.int64)
    show("Annual cycle in nanoseconds", q, q[[4, 0, 2]], [4., 0., 2.],
         365*86400*10**9, [0., 1., 2., 3., 4.])
    separated = np.array([0, 1, 10**18, 10**18+1], dtype=np.int64)
    show("Two separated clusters of knots", separated, separated, [0., 1., 10., 11.],
         2*10**18, [0., 1., 10., 11.])
    p = 2**53 + 1
    show("Last knot before a wide cycle closes", [p-1], [0, p-1], [1., 9.], p, [9.])
    p = 2**60
    show("Fractional knots around phase zero", np.array([p-1, p], dtype=np.uint64),
         [-1.5, .5], [-3., 1.], p, [-2., 0.])
    show("One tick either side of zero", p//2 + np.array([-1, 0, 1]),
         [0, p], [-1., 1.], 4*p, [-2.**-59, 0., 2.**-59])
    p = 2**64 - 1
    show("Unsigned closing segment", np.array([p-2, p-1, p, 1, 2], dtype=np.uint64),
         np.array([2, p-2], dtype=np.uint64), [2., -2.], p, [-2., -1., 0., 1., 2.])
