"""Check large-period interpolation against independently bracketed rational values."""
from bisect import bisect_right
from fractions import Fraction
from math import isfinite
from random import Random

import numpy as np


def exact(x, xp, fp, period):
    cycle = abs(Fraction(period))
    points = sorted(zip((Fraction(v) % cycle for v in xp.tolist()), fp.tolist()),
                    key=lambda t: t[0])
    phases = [t for t, _ in points]
    assert len(phases) == len(set(phases))
    curve = [(phases[-1]-cycle, points[-1][1]), *points, (phases[0]+cycle, points[0][1])]
    out = []
    for query in x.ravel().tolist():
        if not isfinite(query):
            out.append(float("nan"))
            continue
        phase = Fraction(query) % cycle
        i = bisect_right(phases, phase)
        (a, lo), (b, hi) = curve[i:i+2]
        if phase == a:
            out.append(lo)
            continue
        t = (phase-a)/(b-a)
        def blend(u, v):
            if not isfinite(u) or not isfinite(v):
                return u+v
            return float(Fraction(u) + t*(Fraction(v)-Fraction(u)))
        z = (complex(blend(lo.real, hi.real), blend(lo.imag, hi.imag))
             if fp.dtype.kind == "c" else blend(lo, hi))
        out.append(z)
    return np.array(out, dtype=fp.dtype).reshape(x.shape)


def run():
    rng = Random(20261204)
    tiny = np.nextafter(0., 1.).item()
    big = np.finfo(float).max.item()
    count = 0
    def check(x, xp, fp, p):
        nonlocal count
        x, xp, fp = map(np.asarray, (x, xp, fp))
        with np.errstate(invalid='ignore', under='ignore'):
            expected = exact(x, xp, fp, p)
            got = np.interp(x, xp, fp, period=p)
        assert np.shape(got) == expected.shape and np.asarray(got).dtype == expected.dtype
        # Checking the components separately also compares the finite component
        # when its complex partner is NaN.
        np.testing.assert_array_equal(np.real(got), expected.real)
        if fp.dtype.kind == 'c':
            np.testing.assert_array_equal(np.imag(got), expected.imag)
        count += x.size
    for dtype in ('<i8', '>i8', '<u8', '>u8'):
        limits = np.iinfo(dtype)
        for p in (2**53+1, 365*86400*10**9, 2**61+13, 2**63-1, 2**63, 2**64-59, 2**64, 2**85+5):
            for _ in range(8):
                knots = [rng.randint(limits.min, limits.max) for _ in range(6)]
                xs = [limits.min, limits.max, 0, 1, *knots] + [rng.randint(limits.min, limits.max) for _ in range(22)]
                amplitudes = [rng.uniform(-4., 8.), tiny, -tiny, rng.uniform(-7., 7.), big, -big]
                rng.shuffle(amplitudes)
                fp = np.array(amplitudes)
                c = np.empty(6, dtype=complex)
                c.real, c.imag = fp, fp[::-1]
                for samples in (fp, c):
                    check(np.array(xs, dtype=dtype).reshape(4, 8),
                          np.array(knots, dtype=dtype), samples, p)
    for p in (2**53+1, 2**60, 2**63-1, 2**64+17):
        # Exercise both directions of a mixed integer/floating coordinate call.
        for dtype in (np.int64, np.uint64):
            lim = np.iinfo(dtype)
            x = np.array([lim.min, lim.max, 0, 1, 2, 2**53+1], dtype=dtype)
            for knots in ([-.25, tiny, 2.5, 2.**65],
                          [-2.**200, -.875, 1.25, 3.75]):
                if len({Fraction(t) % p for t in knots}) < len(knots):
                    continue
                check(x, np.array(knots), np.array([-big, big, -tiny, tiny]), p)
        x = np.array([np.nan, np.inf, -np.inf, -.25, tiny, 2.5, -2.**100, 2.**230])
        check(x, np.array([0, 2**53-1, 2**53+3, -1]), np.array([1., 3., -big, tiny]), p)
    width = 2**60
    for pos in (0, 1, width//2, width-2):
        x = np.array([pos+k for k in range(3)])
        for lo, hi in ((-1., 1.), (tiny, 2*tiny), (big, -big), (-0., 0.),
                       (1., np.nextafter(1., 2.)), (1., float('inf')),
                       (float('inf'), -float('inf')), (float('nan'), 3.)):
            check(x, np.array([0, width]), np.array([lo, hi]), 4*width)
    # Halfway between adjacent floats tests round-to-nearest-even in both directions.
    for v in (1., np.nextafter(1., 2.)):
        for sign in (-1., 1.):
            xp = 10**18+np.array([0, 2])
            check(xp[:1]+1, xp, sign*np.array([v, np.nextafter(v, 2.)]), 2*10**18)
    # Repeated phases with equal values have a unique interpolant.
    p = 2**60
    got = np.interp(np.array([0, 1, p//2, p-1, p]), [0, p], [4., 4.], period=p)
    np.testing.assert_array_equal(got, np.full(5, 4.))
    check(np.empty((2, 0), dtype=np.int64), np.array([0, p-1]), np.array([0., 2.]), p)
    check(np.array(p-1), np.array([0, p-1]), np.array([0., -0.]), p)
    assert np.signbit(np.interp(p-1, [0, p-1], [0., -0.], period=p))
    print(f"{count} public outputs matched rational interpolation, including shapes and dtypes.")
    print("Also checked coincident equal-valued knots, signed zero at a knot and empty queries.")


if __name__ == '__main__':
    run()
