from fractions import Fraction

import matplotlib
import numpy as np
from matplotlib import colors


def linear_reference(values):
    lower, upper = map(lambda x: Fraction(float(x)), (values[0], values[-1]))
    return [(Fraction(float(x)) - lower) / (upper - lower) for x in values]


print(f"Matplotlib {matplotlib.__version__}, NumPy {np.__version__}")
for dtype, limit in [(np.float16, 60000), (np.float32, 3e38), (np.float64, 1e308)]:
    data = np.array([-limit, -limit / 2, 0, limit / 2, limit], dtype=dtype)
    limits = dict(vmin=float(data[0]), vmax=float(data[-1]))
    exact = linear_reference(data)
    for label, norm, gamma in [
        ("Normalize", colors.Normalize(**limits), 1),
        ("PowerNorm(gamma=2)", colors.PowerNorm(2, **limits), 2),
    ]:
        expected = np.array([float(x**gamma) for x in exact], dtype=dtype)
        print(f"{dtype.__name__} {label}")
        print(f"  forward {norm(data).tolist()}, expected {expected.tolist()}")
        print(f"  inverse {norm.inverse(expected).tolist()}, expected {data.tolist()}")
