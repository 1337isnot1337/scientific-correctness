from fractions import Fraction
from itertools import product

import matplotlib
import numpy as np
from matplotlib import colors
from matplotlib.colorizer import Colorizer

checked = 0
for dtype, proportions, gamma in product(
    (np.float16, np.float32, np.float64),
    ((0.625, 0.75), (0.75, 0.625), (0.75, 0.75)),
    (None, 1, 2),
):
    largest = float(np.finfo(dtype).max)
    lower = dtype(-largest * proportions[0])
    upper = dtype(largest * proportions[1])
    values = np.array([lower, lower / 2, 0, upper / 2, upper], dtype=dtype)
    a, b = Fraction(float(lower)), Fraction(float(upper))
    linear = [(Fraction(float(value)) - a) / (b - a) for value in values]
    limits = dict(vmin=float(lower), vmax=float(upper))
    norm = colors.Normalize(**limits) if gamma is None else colors.PowerNorm(gamma, **limits)
    expected = np.array([float(value ** (gamma or 1)) for value in linear], dtype=dtype)
    np.testing.assert_allclose(norm(values), expected, rtol=3 * np.finfo(dtype).eps)
    checked += len(values)

limit = 1e308
values = np.array([-limit, 0, limit])
ratios = np.array([0., 0.5, 1.])
cmap = matplotlib.colormaps["viridis"]
norm = colors.Normalize(vmin=-limit, vmax=limit)
np.testing.assert_array_equal(Colorizer(cmap=cmap, norm=norm).to_rgba(values), cmap(ratios))
assert len(np.unique(cmap(ratios), axis=0)) == 3
print(f"{checked} normalized values matched the exact affine and power formulas.")
print("Colorizer assigned the three expected distinct RGBA colors.")
