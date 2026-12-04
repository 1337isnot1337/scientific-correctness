"""Compare sklearn's Poisson/Gamma losses to 120-digit definitions."""
from decimal import Decimal, localcontext
import warnings

import numpy as np
import sklearn
from sklearn.metrics import d2_tweedie_score, mean_gamma_deviance, mean_poisson_deviance


def reference(observed, predicted, power):
    with localcontext() as ctx:
        ctx.prec = 120
        y = Decimal.from_float(float(observed))
        m = Decimal.from_float(float(predicted))
        if y == 0 and power == 1:
            return float(2*m)
        r = y/m
        return float(2*(y*r.ln() - y + m) if power == 1 else 2*(r - 1 - r.ln()))


if __name__ == '__main__':
    print('scikit-learn', sklearn.__version__, 'NumPy', np.__version__)
    for dtype, small, large in [(np.float32, 1e-30, 1e20), (np.float64, 1e-300, 1e300)]:
        for y, m in [(small, large), (large, small)]:
            y, m = dtype(y), dtype(m)
            print(dtype.__name__, 'observed target', y, 'prediction', m)
            for power, metric in [(1, mean_poisson_deviance), (2, mean_gamma_deviance)]:
                with warnings.catch_warnings(record=True) as caught:
                    warnings.simplefilter('always')
                    actual = metric(np.array([y]), np.array([m]))
                with np.errstate(over='ignore'):
                    expected = float(dtype(reference(y, m, power)))
                print(metric.__name__, 'returned', actual, 'expected', expected,
                      'warnings', sorted({str(w.message) for w in caught}))

    with warnings.catch_warnings(record=True):
        warnings.simplefilter('always')
        score = d2_tweedie_score([1e-300, 1.], [1e300, 1.], power=1)
    # The targets have mean 0.5 to float64 precision.
    null = (reference(1e-300, 0.5, 1) + reference(1., 0.5, 1))/2
    model = reference(1e-300, 1e300, 1)/2
    print('Poisson D2 returned', score, 'expected', 1-model/null)
