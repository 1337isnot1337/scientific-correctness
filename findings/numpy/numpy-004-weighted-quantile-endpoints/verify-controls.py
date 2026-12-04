from fractions import Fraction
from itertools import permutations

import numpy as np

from reproduce import exact_quantile


rows = [[12, 5, 9, 2, 17], [15, 4, 8, 3, 19], [1, 20, 9, 12, 2]]
frequencies = [[1, 0, 4095, 1, 0], [0, 2, 1, 91, 0], [9, 0, 0, 0, 0]]
a, w = np.array(rows), np.array(frequencies)
checks = 0
for dtype in (np.float16, np.float32, np.float64):
    for func in (np.quantile, np.nanquantile, np.percentile, np.nanpercentile):
        stop = 100 if "percentile" in func.__name__ else 1
        q = np.array([[stop, 0], [0, stop / 2]], dtype=dtype)
        expected = np.array([
            [[exact_quantile(row, weights, float(qq) / stop)
              for row, weights in zip(rows, frequencies)] for qq in v] for v in q
        ])
        for x, weights, axis in [(a, w, 1), (a.T, w.T, 0)]:
            out = np.empty((*expected.shape, 1) if axis == 1 else
                           (*expected.shape[:-1], 1, expected.shape[-1]), dtype=float)
            got = func(x, q, axis=axis, weights=weights, method="inverted_cdf",
                       keepdims=True, out=out)
            assert got is out
            np.testing.assert_array_equal(np.squeeze(got, axis=axis+q.ndim), expected)
            checks += expected.size
print("axis, keepdims, strided data, and out:", checks, "exact comparisons")

checks = 0
for dtype in (np.float16, np.float32, np.float64):
    for order in permutations(range(4)):
        values = np.array([8, 2, 2, 11])[list(order)]
        weights = np.array([4095, 1, 1, 0])[list(order)]
        q = np.array([1, 0, 0.25, 0.75], dtype=dtype)
        actual = np.quantile(values, q, weights=weights, method="inverted_cdf")
        expanded = np.quantile(np.repeat(values, weights), q, method="inverted_cdf")
        np.testing.assert_array_equal(actual, expanded)
        checks += q.size
print("integer frequency expansion with ties and permutations:", checks, "comparisons")

for dtype in (np.float16, np.float64):
    q = np.array([0, 1], dtype=dtype)
    values, weights = [np.nan, 8, 2, 5], [5, 2.0**-600, 2.0**-600, 2.0**600]
    np.testing.assert_array_equal(np.nanquantile(values, q, weights=weights,
                                                method="inverted_cdf"), [2, 8])
    assert np.isnan(np.quantile(values, q, weights=weights, method="inverted_cdf")).all()
    obj = np.array([Fraction(2, 3), Fraction(1, 2)], dtype=object)
    assert np.quantile(obj, dtype(1), weights=[1, 2.0**54], method="inverted_cdf") == Fraction(2, 3)
print("NaN propagation and omission, object-valued scalar endpoints: passed")

with np.errstate(invalid="ignore", over="ignore"):
    for bad in ([0., 0.], [np.inf, 1.], [np.nan, 1.], [-1., 2.],
                [np.finfo(np.float64).max] * 2):
        try:
            np.quantile([2, 8], [0, 1], weights=bad, method="inverted_cdf")
        except ValueError:
            continue
        raise AssertionError(bad)
print("5 upstream weight-validation cases: passed")

q_out = np.array([1, 0], dtype=np.float16)
np.quantile([1, 7, 13], q_out, out=q_out, weights=[1, 2**26, 1], method="inverted_cdf")
np.testing.assert_array_equal(q_out, [13, 1])
x = np.arange(24).reshape(2, 3, 4)
weights = np.zeros_like(x, dtype=float)
weights[0, 1, :] = 2.0**-600
weights[1, 0, :] = 2.0**600
weights[1, 2, :] = 2.0**-600
for func in (np.quantile, np.nanquantile):
    got = func(x, [0, 1], weights=weights, axis=(0, 1), method="inverted_cdf")
    np.testing.assert_array_equal(got, [x[0, 1], x[1, 2]])
print("aliased query/output and tuple-axis endpoints: passed")
