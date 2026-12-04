from fractions import Fraction

import matplotlib
import numpy as np
from matplotlib.colors import BoundaryNorm


print(f"Matplotlib {matplotlib.__version__}, NumPy {np.__version__}")
for nbins, bin_index in [(26, 25), (106, 21), (106, 105)]:
    expected = Fraction(255 * bin_index, nbins - 1)
    assert expected.denominator == 1
    value = bin_index + 0.5
    actual = BoundaryNorm(np.arange(nbins + 1), 256)(value)
    print(f"{nbins} bins, value {value}: index {actual}, expected {expected}")
