"""Numerical integration of the defining minimum density in two examples."""
import math
import sys
from statistics import NormalDist

import mpmath as mp


def reference(a, b, cuts):
    with mp.workdps(90):
        # Translate to the first mean before evaluating the densities.
        d = mp.mpf(b.mean) - mp.mpf(a.mean)
        s, t = mp.mpf(a.stdev), mp.mpf(b.stdev)
        norm = mp.sqrt(2*mp.pi)

        def integrand(x):
            f = mp.exp(-(x/s)**2/2) / s
            g = mp.exp(-((x-d)/t)**2/2) / t
            return min(f, g) / norm

        return float(mp.quad(integrand, cuts))


if __name__ == '__main__':
    print(sys.version.splitlines()[0])
    a = NormalDist(0, 1)
    for mean in (1.5, 12.):
        b = NormalDist(mean, math.nextafter(1., 2.))
        # One crossing is within a few ulps of the midpoint. The other
        # falls below -20. The narrow normal has less than 6e-89 mass
        # outside these limits in either example.
        cuts = [-20, 0, mean/2, mean, mean+20]
        print('means 0 and', mean, 'adjacent widths, returned', a.overlap(b))
        print('adjacent widths, quadrature', reference(a, b, cuts))
        print('equal widths, exact formula', math.erfc(mean/(2*math.sqrt(2))))

    # For equal means and widths 1 and 2, the crossings lie at +/-c.
    with mp.workdps(90):
        c = mp.sqrt(8*mp.log(2)/3)
    for mu in (0, 2**55):
        a, b = NormalDist(mu, 1), NormalDist(mu, 2)
        print('common mean', mu, 'returned', a.overlap(b),
              'quadrature', reference(a, b, [-20, -c, 0, c, 20]))
