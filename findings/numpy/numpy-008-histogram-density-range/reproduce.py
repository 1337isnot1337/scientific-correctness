from fractions import Fraction
from math import prod

import numpy as np


print(f"NumPy {np.__version__} ({np.version.git_revision})")
with np.errstate(over="ignore", under="ignore"):
    for exponents in ((-700, -700, 700, 700), (700, 700, -700, -700),
                      (-700, 700, -700, 700)):
        widths = [2.**exp for exp in exponents]
        bins = [[0.0, width] for width in widths]
        density, _ = np.histogramdd(np.zeros((1, 4)), bins, density=True)
        exact = 1 / prod(map(Fraction, widths))
        print(f"histogramdd widths=2**{exponents}: {density.item():.16g}, exact {exact}")

    for width_exp, weight_exp in ((600, 0), (600, -800), (-600, 800)):
        width, weight = 2.**width_exp, 2.**weight_exp
        density, _ = np.histogram([0.0], [0.0, width], density=True, weights=[weight])
        exact = float(1 / Fraction(width))
        print(f"histogram width=2**{width_exp}, weight=2**{weight_exp}: "
              f"{density.item():.16g}, reference {exact:.16g}")

    bins = [[0.0, 2.**500], [0.0, 2.**-100]]
    density, _, _ = np.histogram2d([0.0], [0.0], bins, density=True, weights=[2.**-800])
    exact = float(1 / prod(Fraction(edge[1]) for edge in bins))
    print(f"histogram2d width exponents=(500,-100), weight=2**-800: "
          f"{density.item():.16g}, reference {exact:.16g}")
