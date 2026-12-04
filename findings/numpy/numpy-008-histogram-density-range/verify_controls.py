from fractions import Fraction
from itertools import product
from math import prod

import numpy as np


cases = [
    ((600,), -800), ((-600,), 800), ((500, -100), -800),
    ((-700, -700, 700), 0), ((700, 700, -700), 0),
    ((-700, -700, 700, 700), 0), ((700, 700, -700, -700), 0),
]
checked = 0
for exponents, weight_exp in cases:
    scales = [2.**exp for exp in exponents]
    edges = [[0., size, 3 * size] for size in scales]
    shape = (2,) * len(scales)
    indices = list(product(range(2), repeat=len(scales)))
    points = np.asarray([
        [scales[j] * (0.5 if idx == 0 else 2) for j, idx in enumerate(index)]
        for index in indices
    ])
    # Signed weights exercise the same algebra and keep the summed weight finite.
    weights = [(-1 if i % 3 == 0 else i + 2) * 2.**weight_exp
               for i in range(len(points))]
    total = sum(map(Fraction, weights))
    expected = np.empty(shape)
    for index, weight in zip(indices, weights):
        volume = prod(Fraction(edges[j][idx + 1]) - Fraction(edges[j][idx])
                      for j, idx in enumerate(index))
        expected[index] = float(Fraction(weight) / (total * volume))

    with np.errstate(over="raise", under="raise"):
        hist, _ = np.histogramdd(points, edges, weights=weights, density=True)
        np.testing.assert_allclose(hist, expected, rtol=2e-15, atol=0)
        order = tuple(reversed(range(len(scales))))
        permuted, _ = np.histogramdd(points[:, order], [edges[j] for j in order],
                                     weights=weights, density=True)
        np.testing.assert_allclose(permuted, expected.transpose(order), rtol=2e-15, atol=0)
    checked += 2 * len(indices)

for exp, error in ((-700, "over"), (700, "under")):
    edges = [[0., 2.**exp]] * 2
    with np.errstate(**{error: "raise"}):
        np.testing.assert_raises(FloatingPointError, np.histogramdd,
                                 [[0.], [0.]], edges, density=True)
print(f"{checked} exact-reference bin comparisons, including axis permutations")
print("Caller's error policy raises for out-of-range final densities")

for dtype in (np.float64, np.longdouble):
    exp = np.finfo(dtype).maxexp // 2 + 100
    widths = np.ldexp(np.ones(4, dtype=dtype), [-exp, -exp, exp, exp])
    edges = [np.array([0, width], dtype=dtype) for width in widths]
    with np.errstate(over="raise", under="raise"):
        hist, _ = np.histogramdd(np.zeros((1, 4)), edges, density=True)
    np.testing.assert_array_equal(hist, 1.)
    np.testing.assert_equal(hist.dtype, np.dtype(dtype))
    print(f"{hist.dtype}: density {hist.item()} in unit-volume bin")
