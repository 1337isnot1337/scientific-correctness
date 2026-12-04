"""Compare public SciPy distances with an exact feature-weight calculation."""
from fractions import Fraction

import numpy as np
import scipy
from scipy.spatial.distance import cdist, pdist, russellrao


def reference(u, v, weights):
    exact = [Fraction(float(w)) for w in weights]
    return sum(w for x, y, w in zip(u, v, exact) if not (x and y)) / sum(exact)


def show(name, u, v, weights):
    expected = reference(u, v, weights)
    print(f"{name}: exact={expected} ({float(expected):.17g})")
    print(f"  scalar={float(russellrao(u, v, w=weights)):.17g}  "
          f"pdist={pdist([u, v], 'russellrao', w=weights)[0]:.17g}  "
          f"cdist={cdist([u], [v], 'russellrao', w=weights)[0, 0]:.17g}")


print(f"SciPy {scipy.__version__}; NumPy {np.__version__}")
x = np.ones(4096, dtype=bool)
y = x.copy()
y[-1] = False
show("4096 unit weights (float16)", x, y, np.ones(x.size, dtype=np.float16))
print(f"  same Boolean data with weights omitted={float(russellrao(x, y)):.17g}")
for dtype, small in [(np.float32, 2.**-25), (np.float64, 2.**-54)]:
    show(f"two features ({dtype.__name__})", [True, False], [True, True],
         np.array([1, small], dtype=dtype))
show("equal-weight control", [True, False], [True, True], [1., 1.])
