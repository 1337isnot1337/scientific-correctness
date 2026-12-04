"""Exact finite-sample quantiles, including genuine jumps and zero-weight rows."""
from fractions import Fraction
from itertools import product

import array_api_strict
import numpy as np
from sklearn import config_context
from sklearn.ensemble._hist_gradient_boosting.binning import _find_binning_thresholds
from sklearn.metrics import median_absolute_error
from sklearn.utils.stats import _weighted_percentile, _weighted_percentile_1d_sorted


def quantile(values, weights, rank):
    support = sorted((Fraction(float(v)), Fraction(float(w))) for v, w in
                     zip(values, weights) if w > 0 and not np.isnan(v))
    target = Fraction(int(rank), 100) * sum(w for _, w in support)
    acc = Fraction(0)
    for i, (value, weight) in enumerate(support):
        acc += weight
        if acc > target or i == len(support)-1:
            return float(value)
        if acc == target:
            return float((value + support[i+1][0])/2)


ranks = np.arange(0, 101)
v = np.array([0, 4, 8, 16])
counts = {"generic": 0, "sorted": 0, "binning": 0, "public medians": 0}
for name, xp in [("numpy", np), ("array_api_strict", array_api_strict)]:
    for dtype_name, exponent in [("float32", -25), ("float64", -55)]:
        dtype = getattr(np, dtype_name)
        with config_context(array_api_dispatch=(name != "numpy")):
            for weights, shift in product(([3, 1, 0, 0], [1, 1, 1, 1],
                                           [0, 29, 0, 71], [7, 10, 13, 70]),
                                          (exponent, 0, -exponent)):
                w = np.array(weights, dtype=dtype)*2.**shift
                y = v.astype(dtype)
                if name == "array_api_strict" and np.any(w == 0):
                    # The existing zero-weight path uses indexing unsupported
                    # by Array API Strict; exercise zero weights with NumPy.
                    continue
                ref = np.array([quantile(y, w, rank) for rank in ranks])
                data = np.column_stack([y, y[::-1]])
                # Each output column must have its own CDF after sorting.
                array = xp.asarray(data, dtype=getattr(xp, dtype_name))
                weight = xp.asarray(w)
                result = _weighted_percentile(array, weight, xp.asarray(ranks), average=True)
                np.testing.assert_array_equal(np.asarray(result)[0], ref)
                other = [quantile(y[::-1], w, rank) for rank in ranks]
                np.testing.assert_array_equal(np.asarray(result)[1], other)
                counts["generic"] += 2 * len(ranks)
                measured = median_absolute_error(xp.zeros_like(array), array,
                                                 sample_weight=weight, multioutput="raw_values")
                np.testing.assert_array_equal(np.asarray(measured), [ref[50], other[50]])
                counts["public medians"] += 2
                if name == "numpy":
                    positive = w > 0
                    result = _weighted_percentile_1d_sorted(y[positive], w[positive], ranks)
                    np.testing.assert_array_equal(result, ref)
                    counts["sorted"] += len(ranks)
                    if sum(positive) > 2:
                        threshold = _find_binning_thresholds(y.astype(np.float64), 2, sample_weight=w.astype(np.float64))
                        np.testing.assert_array_equal(threshold, [ref[50]])
                        counts["binning"] += 1

# Normalizing by the total can underflow the smallest positive weight.
# The zeroth percentile must still find the minimum positive-weight observation.
minimum = float(np.nextafter(0.0, 1.0))
for w in ([0., minimum, 1.], [0., minimum, 2.**1000]):
    np.testing.assert_array_equal(
        _weighted_percentile([0., 4., 8.], w, [0, 100], average=True), [4., 8.]
    )
print(counts)
print("Extreme lower-endpoint checks passed.")
