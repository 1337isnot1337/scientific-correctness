"""Independent finite-support comparisons for the proposed Boltzmann fix."""

import warnings

import numpy as np
from numpy.testing import assert_allclose, assert_equal
from scipy.stats import boltzmann

from reproduce import reference


def main():
    probabilities = [0.01, 0.1, 0.34, 0.6, 0.91, 1-2**-40, 1-2**-52, 1-2**-53]
    cases = 0
    for n in [1, 2, 4, 7, 31, 256]:
        for a in [float.fromhex('0x0.0000000000001p-1022'), 1e-17, 1e-12, 1e-7,
                  0.99/n, 1/n, 1.01/n, 2/n, 0.75, 8.0, np.uint8(40)]:
            precision = 390 if float(a) < 1e-300 else 100
            pmf, cdf, quantiles, moments = reference(a, n, probabilities, precision)
            k = np.arange(n)
            d = boltzmann(a, n)
            assert_allclose(d.pmf(k), pmf, rtol=2e-13, atol=np.nextafter(0., 1.))
            assert_allclose(d.cdf(k), cdf, rtol=2e-15)
            sf = np.r_[np.cumsum(pmf[:0:-1])[::-1], 0.]
            assert_allclose(d.sf(k), sf, rtol=2e-13, atol=np.nextafter(0., 1.))
            assert_equal(d.ppf(probabilities), quantiles)
            assert_allclose(d.stats(moments='mvsk'), moments, rtol=2e-11,
                            atol=np.nextafter(0., 1.))
            cases += 1
    # Distinct support sizes on rows and rates on columns, including a singleton.
    rates = np.array([[1e-17, 0.4, 3.]])
    sizes = np.array([[1], [2], [8]])
    expected = np.array([[reference(a, int(n), [], 100)[3] for a in rates[0]]
                         for n in sizes[:, 0]])
    assert_allclose(np.moveaxis(boltzmann.stats(rates, sizes, moments='mvsk'), 0, -1),
                    expected, rtol=2e-11)
    print(f'{cases} finite-support comparisons passed for PMF, CDF, SF, PPF and four moments.')
    print('Broadcasting passed across three support sizes and three rates.')


if __name__ == '__main__':
    with warnings.catch_warnings():
        warnings.simplefilter('error', RuntimeWarning)
        main()
