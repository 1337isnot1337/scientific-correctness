import math

import numpy as np
import scipy
from scipy.stats import circstd, circvar


print(f"SciPy runtime {scipy.__version__}")
for dtype, angle in ((np.float32, 1e-5), (np.float64, 1e-9), (np.float64, 1e-200)):
    samples = np.array([-angle, angle], dtype=dtype)
    delta = float(samples[1])
    # The two sines cancel, so the resultant length is cos(delta).
    variance = 2 * math.sin(delta / 2)**2
    # When the variance underflows, the cubic correction to delta is negligible.
    standard_deviation = math.sqrt(-2 * math.log1p(-variance)) if variance else delta
    print(f"{dtype.__name__} with delta={delta:.17g}")
    print(f"  circvar={float(circvar(samples)):.17g}, reference={variance:.17g}")
    print(f"  circstd={float(circstd(samples)):.17g}, reference={standard_deviation:.17g}")
