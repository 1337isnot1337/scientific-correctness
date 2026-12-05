"""Compare periodic interpolation and phase reduction against exact rational arithmetic."""
from bisect import bisect_right
from fractions import Fraction
from random import Random
import warnings

import numpy as np
from numpy.lib._function_base_impl import _interp_phase


def check_phases():
    rng = Random(3817)
    periods = (1, 4, 7, 360., 1_000_000_000, 2.5, 1.1, .1,
               np.nextafter(1., 0.).item(), float(np.nextafter(0., 1.)*3),
               2**53-1, 2**53+1, 2**63-1, 2**63, 2**64-59, 2**64, 2**80+1, 1e100)
    count = 0
    for dtype in ('i1', 'u1', '<i2', '>u2', '<i4', '>u4', '<i8', '>i8', '<u8', '>u8'):
        limits = np.iinfo(dtype)
        extrema = {limits.min, limits.max, 0, 1}
        for boundary in (-2**53, 2**53, 2**63):
            extrema.update(v for v in range(boundary-2, boundary+3) if limits.min <= v <= limits.max)
        points = list(sorted(extrema)) + [rng.randint(limits.min, limits.max) for _ in range(128)]
        for period in periods:
            reference = [float(Fraction(t) % Fraction(period)) for t in points]
            np.testing.assert_array_equal(_interp_phase(np.array(points, dtype=dtype), period), reference)
            count += len(points)
    print(f"{count} integer phases equalled correctly rounded rational remainders.")


def exact_interpolate(queries, knots, samples, period):
    cycle = abs(Fraction(period))
    knots = sorted((Fraction(k) % cycle, complex(v)) for k, v in zip(knots, samples))
    phases = [k for k, _ in knots]
    assert len(set(phases)) == len(knots)
    wrapped = [(phases[-1]-cycle, knots[-1][1]), *knots, (phases[0]+cycle, knots[0][1])]
    result = []
    for t in queries:
        phase = Fraction(t) % cycle
        idx = bisect_right(phases, phase)
        (a, u), (b, v) = wrapped[idx:idx+2]
        w = (phase-a)/(b-a)
        def mix(left, right):
            return float((1-w)*Fraction(left) + w*Fraction(right))
        result.append(complex(mix(u.real, v.real), mix(u.imag, v.imag)))
    return result


def check_interpolants():
    rng = Random(6704)
    count = 0
    for dtype in ('<i8', '>i8', '<u8', '>u8'):
        limits = np.iinfo(dtype)
        x = np.array([limits.min, limits.max, 0, 1] +
                     [rng.randint(limits.min, limits.max) for _ in range(60)], dtype=dtype)
        for period in (4., -7., 360, 2.5, -1.1, .1, 1e9):
            p = abs(period)
            knots = [p*.25, p*.875, 0., p*.5]
            for fp in ([2, -3, 1, 9], [2+3j, -3-4j, 1-1j, 9+4j]):
                expected = exact_interpolate(x.tolist(), knots, fp, period)
                a = np.interp(x.reshape(8, 8), knots, fp, period=period)
                np.testing.assert_allclose(a, np.reshape(expected, (8, 8)), rtol=3e-14, atol=5e-15)
                count += x.size
        for period in (11, 9.25, 0.375):
            n = 10**18 if limits.min == 0 else -10**18
            offsets = [3, 0, 1, 7] if period != .375 else [2, 0, 1]
            knots = np.array([n+i for i in offsets], dtype=dtype)
            fp = [3-2j, 1+4j, 9-7j, 0][:len(knots)]
            mixed = [0., .25, 1., 2.5, -.125]
            queries = [mixed, x]
            for query in queries:
                q = np.asarray(query)
                expected = exact_interpolate(q.tolist(), knots.tolist(), fp, period)
                np.testing.assert_allclose(np.interp(q, knots, fp, period=period),
                                           expected, rtol=3e-14, atol=5e-15)
                count += q.size
    print(f"{count} public interpolation outputs matched independently selected segments and rational weights.")


def check_controls():
    for typ in (np.int8, np.int16, np.int32, np.int64):
        p = np.iinfo(typ).min
        xp = [0., 16., 32., 96.]
        for kind in (typ(p), np.array(p, dtype=typ)):
            with warnings.catch_warnings():
                warnings.simplefilter('error')
                got = np.interp([0, 3, 17, 34, 96, 100], xp, [0, 1, 3, 5], period=kind)
            expected = exact_interpolate([0, 3, 17, 34, 96, 100], xp, [0, 1, 3, 5], p)
            np.testing.assert_allclose(got, expected, atol=0, rtol=5e-15)
    for dtype in (float, complex):
        fp = np.array([1., 5., 3.], dtype=dtype)
        value = np.interp(np.uint64(2**64-1), [0., 1., 2.], fp, period=4.)
        assert np.ndim(value) == 0
        np.testing.assert_equal(value, 2.)
    assert np.interp(np.empty((0, 2), dtype=np.int64), [0., 1.], [3., 1.], period=4).shape == (0, 2)
    print("Minimum signed periods, zero-dimensional periods, scalars, and empty query shapes passed.")


if __name__ == '__main__':
    check_phases()
    check_interpolants()
    check_controls()
