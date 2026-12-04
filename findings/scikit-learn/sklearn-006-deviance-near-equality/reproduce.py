from decimal import Decimal, localcontext

import numpy as np
import sklearn
from sklearn.metrics import d2_tweedie_score, mean_gamma_deviance, mean_poisson_deviance


def deviance_reference(observed, predicted, power):
    with localcontext() as ctx:
        ctx.prec = 80
        y = Decimal.from_float(float(observed))
        fit = Decimal.from_float(float(predicted))
        if power == 1:
            return 2 * (y * (y / fit).ln() + (fit - y)) if y else 2 * fit
        return 2 * ((fit / y).ln() + y / fit - 1)


def main():
    print(f"scikit-learn {sklearn.__version__}")
    for dtype, step in [(np.float32, 2.0**-18), (np.float64, 2.0**-30)]:
        observed = np.array([1], dtype=dtype)
        predicted = np.array([1 + step], dtype=dtype)
        spread = np.array([1 - step, 1 + step], dtype=dtype)
        print(f"{dtype.__name__}, observed {observed[0]:.17g}, fit {predicted[0]:.17g}")
        for power, metric in [(1, mean_poisson_deviance), (2, mean_gamma_deviance)]:
            expected = deviance_reference(observed[0], predicted[0], power)
            print(
                f"  {metric.__name__}: actual {metric(observed, predicted):.17g}, "
                f"reference {expected:.17g}"
            )
            numerator = sum(
                deviance_reference(y, y_pred, power)
                for y, y_pred in zip(spread, spread[::-1], strict=True)
            )
            denominator = sum(deviance_reference(y, 1, power) for y in spread)
            try:
                actual = d2_tweedie_score(spread, spread[::-1], power=power)
            except ZeroDivisionError:
                actual = "ZeroDivisionError"
            print(
                f"  D² power {power}: actual {actual}, "
                f"reference {1 - numerator / denominator:.17g}"
            )


if __name__ == "__main__":
    main()
