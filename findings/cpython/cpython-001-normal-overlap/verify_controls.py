"""Find intersections by bisection and evaluate Gaussian areas in high precision."""
import math
from statistics import NormalDist

import mpmath as mp


def reference(a, b):
    if a.stdev > b.stdev:
        a, b = b, a
    # Resolve small differences of CDFs for widths with very different scales.
    extra = max(0, int(math.log10(b.stdev) - math.log10(a.stdev)))
    with mp.workdps(90 + extra):
        s, t = mp.mpf(a.stdev), mp.mpf(b.stdev)
        r = s / t
        d = abs(mp.mpf(a.mean) - mp.mpf(b.mean)) / t
        root2 = mp.sqrt(2)
        if s == t:
            return float(mp.erfc(d / (2*root2)))

        # In coordinates centered on the narrower curve, find where the
        # log densities agree. The narrower curve is higher at zero.
        def log_difference(z):
            return 2*mp.log(t/s) + (r*z-d)**2 - z**2

        def crossing(direction):
            inner, outer = mp.mpf(0), mp.mpf(direction)
            while log_difference(outer) > 0:
                outer *= 2
            for _ in range(240):
                m = (inner + outer)/2
                if log_difference(m) > 0:
                    inner = m
                else:
                    outer = m
            return (inner + outer)/2

        left, right = crossing(-1), crossing(1)
        tails = mp.erfc(-left/root2) + mp.erfc(right/root2)
        middle = mp.erfc((d-r*right)/root2) - mp.erfc((d-r*left)/root2)
        return float((tails+middle)/2)


def compare(a, b):
    expected = reference(a, b)
    actual = a.overlap(b)
    assert actual == b.overlap(a), (a, b, actual, b.overlap(a))
    assert 0 <= actual <= 1, (a, b, actual)
    assert math.isclose(actual, expected, rel_tol=2e-12, abs_tol=math.ulp(0.)), (
        a, b, actual, expected)
    return 1


if __name__ == '__main__':
    N = NormalDist
    count = 0
    for narrow in (math.nextafter(1., 0.), 0.99, 0.9, 0.5, 0.125, 1e-5, 1e-15, 1e-25):
        for d in (0., 0.25, 1.5, 3., 12., 30.):
            count += compare(N(0, narrow), N(d, 1))
    for scale in (1e-250, 1e-150, 1, 1e150, 1e250):
        count += compare(N(-scale, scale), N(2*scale, scale*2))
    for common in (0, 1e9, 2**55, 1e150):
        count += compare(N(common, 1), N(common, 2))
    for a, b in [(N(-1.5e308, 1e308), N(1.5e308, 1e308)),
                 (N(0, 1e-300), N(0, 1e20)), (N(0, 1), N(50, 1.01)),
                 (N(0, 1), N(0, math.nextafter(1., 2.)))]:
        count += compare(a, b)
    print(count, 'bisection/CDF comparisons passed, including symmetry and range.')
