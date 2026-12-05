from fractions import Fraction
from math import exp, log, pi

import numpy as np
import sklearn
from sklearn.naive_bayes import GaussianNB


def moments(values, weights):
    """Return the exact weighted mean and population variance."""
    values = [Fraction(float(value)) for value in values]
    weights = [Fraction(float(weight)) for weight in weights]
    total = sum(weights)
    mean = sum(w * x for w, x in zip(weights, values)) / total
    variance = sum(w * (x - mean)**2 for w, x in zip(weights, values)) / total
    return mean, variance, total


def reference(rows, labels, latest, smoothing, probe, weights=None):
    """Evaluate the one-feature Gaussian model from the supplied observations."""
    if weights is None:
        weights = [1] * len(rows)
    epsilon = Fraction(float(smoothing)) * moments(latest, [1] * len(latest))[1]
    means, variances, counts = [], [], []
    for label in (0, 1):
        samples = [row for row, y in zip(rows, labels) if y == label]
        sample_weights = [weight for weight, y in zip(weights, labels) if y == label]
        mean, variance, total = moments(samples, sample_weights)
        means.append(float(mean))
        variances.append(float(variance + epsilon))
        counts.append(total)
    scores = [
        log(float(count / sum(counts))) - log(2 * pi * var) / 2
        - (probe - mean)**2 / (2 * var)
        for mean, var, count in zip(means, variances, counts)
    ]
    numerators = [exp(score - max(scores)) for score in scores]
    return variances, [p / sum(numerators) for p in numerators]


def main():
    print(f"scikit-learn {sklearn.__version__}, NumPy {np.__version__}", flush=True)
    for first, latest, smoothing, probe in [
        ([0, 2, 8, 10], [-8, 8], 0.1, 7.0),
        ([0, 0, 1, 1], [-1e12, 1e12], 1e-9, 1.0),
        ([0, 2, 2.**50, 2.**50 + 2], [0, 2], 1e-9, 1.0),
    ]:
        initial_labels = [0, 0, 1, 1]
        clf = GaussianNB(var_smoothing=smoothing).partial_fit(
            np.array(first)[:, None], initial_labels, classes=[0, 1]
        )
        print(f"first batch {first}, smoothing {clf.epsilon_:.17g}", flush=True)
        clf.partial_fit(np.array(latest)[:, None], [0, 0])
        variance, proba = reference(
            first + latest, initial_labels + [0, 0], latest, smoothing, probe
        )
        print(f"  next batch {latest}, smoothing {clf.epsilon_:.17g}", flush=True)
        print(f"  var {clf.var_[:, 0].tolist()}, expected {variance}", flush=True)
        print(f"  p({probe}) {clf.predict_proba([[probe]])[0].tolist()}, "
              f"expected {proba}", flush=True)


if __name__ == "__main__":
    main()
