"""Check dtype, scale, array namespace, sample weighting and boundary cases."""

import array_api_strict
import numpy as np
from sklearn import config_context
from sklearn.metrics import mean_gamma_deviance, mean_poisson_deviance, mean_tweedie_deviance

from reproduce import reference


def main():
    count = finite = 0
    for xp, dispatch in [(np, False), (array_api_strict, True)]:
        for dtype in (np.float32, np.float64):
            tol = 4e-6 if dtype == np.float32 else 6e-14
            dt = getattr(xp, dtype.__name__)
            info = np.finfo(dtype)
            limit = 100 if dtype == np.float32 else 800
            small = dtype(2.**-limit)
            big = dtype(2.**limit)
            pairs = [(0, 4), (small, big), (big, small), (2, 8), (8, 2),
                     (info.smallest_subnormal, 1), (1, info.smallest_subnormal),
                     (info.smallest_subnormal, info.smallest_subnormal),
                     (1, 1), (float(np.nextafter(dtype(1), dtype(2))), 1),
                     (0.875, 1), (1.125, 1), (1.126, 1), (0.874, 1),
                     (info.max*0.9, info.max*0.28)]
            with config_context(array_api_dispatch=dispatch):
                for y, m in pairs:
                    y, m = dtype(y), dtype(m)
                    for power, metric in ((1, mean_poisson_deviance), (2, mean_gamma_deviance)):
                        if y == 0 and power == 2:
                            continue
                        with np.errstate(over='ignore'):
                            expected = float(dtype(reference(y, m, power)))
                        with np.errstate(over='ignore' if np.isinf(expected) else 'raise',
                                         invalid='raise', divide='raise'):
                            actual = metric(xp.asarray([float(y)], dtype=dt),
                                            xp.asarray([float(m)], dtype=dt))
                        np.testing.assert_allclose(actual, expected, rtol=tol,
                                                   atol=float(info.smallest_subnormal))
                        count += 1
                        finite += int(np.isfinite(expected))
                for power in (1, 2):
                    # Losses range from near zero to large but finite.
                    y = [small, dtype(2), dtype(1.01)]
                    m = [big, dtype(1), dtype(1)]
                    weights = [1., 2., 3.]
                    expected = sum(w*reference(a, b, power)
                                   for w, a, b in zip(weights, y, m))/sum(weights)
                    actual = mean_tweedie_deviance(
                        xp.asarray(y, dtype=dt), xp.asarray(m, dtype=dt), power=power,
                        sample_weight=xp.asarray(weights, dtype=dt))
                    np.testing.assert_allclose(actual, expected, rtol=tol)
    print(f'{count} single-observation comparisons passed ({finite} finite, '
          f'{count-finite} positive infinities beyond dtype range).')
    print('8 weighted comparisons passed across NumPy and Array API strict, float32 and float64.')


if __name__ == '__main__':
    main()
