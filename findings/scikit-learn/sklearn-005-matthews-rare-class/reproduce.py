from decimal import Decimal, localcontext
from fractions import Fraction

from sklearn import __version__
from sklearn.metrics import matthews_corrcoef


def reference(truth, prediction, weights):
    """Correlation of centered one-hot label vectors with exact weighted sums."""
    weights = list(map(Fraction, weights))
    total = sum(weights)
    if total == 0:
        return 0.0
    cov = true_var = pred_var = Fraction(0)
    for label in set(truth) | set(prediction):
        true_mean = sum(w for t, w in zip(truth, weights) if t == label) / total
        pred_mean = sum(w for p, w in zip(prediction, weights) if p == label) / total
        for t, p, w in zip(truth, prediction, weights):
            x, y = int(t == label) - true_mean, int(p == label) - pred_mean
            cov += w * x * y
            true_var += w * x * x
            pred_var += w * y * y
    if true_var == 0 or pred_var == 0:
        return 0.0
    square = cov**2 / (true_var * pred_var)
    with localcontext() as ctx:
        ctx.prec = 80
        absolute = (Decimal(square.numerator) / Decimal(square.denominator)).sqrt()
        return float(absolute if cov >= 0 else -absolute)


if __name__ == "__main__":
    small = 2.0**-54
    print("scikit-learn", __version__)
    for name, truth, pred, w in [
        ("perfect", [0, 1], [0, 1], [1.0, small]),
        ("inverted", [0, 1], [1, 0], [1.0, small]),
        ("one error", [0, 0, 1], [0, 1, 1], [1.0, small, small]),
        ("one error, weight 1e-15", [0, 0, 1], [0, 1, 1], [1.0, 1e-15, 1e-15]),
        ("two rare labels", [0, 1, 2], [0, 2, 1], [1.0, small, small]),
        ("constant prediction", [0, 1], [0, 0], [1.0, small]),
        ("large count in one cell", [0, 0, 0, 1], [0, 0, 1, 1], [1e308] * 4),
        ("balanced control", [0, 1], [0, 1], [1.0, 1.0]),
    ]:
        print(
            name,
            "observed",
            matthews_corrcoef(truth, pred, sample_weight=w),
            "reference",
            reference(truth, pred, w),
        )
