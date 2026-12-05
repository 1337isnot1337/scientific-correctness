"""Report all four robust intercepts on exact integer lines."""
from fractions import Fraction
import numpy as np
from scipy import stats
import scipy


METHODS = ((stats.theilslopes, "separate"), (stats.theilslopes, "joint"),
           (stats.siegelslopes, "separate"), (stats.siegelslopes, "hierarchical"))


if __name__ == "__main__":
    print("SciPy", scipy.__version__, "NumPy", np.__version__)
    k = np.arange(4, dtype=np.int64)
    x1 = 10**18 + 128*k
    x2 = 10**18 + 384*k
    samples = [
        ("unit intercept", x1.tolist(), (x1+1).tolist()),
        ("one-third slope", x2.tolist(), ((x2+5)//3).tolist()),
        ("unit determinant", [420196140727489673, 679891637638612258],
         [259695496911122585, 420196140727489673]),
    ]
    for name, x, y in samples:
        slope = Fraction(y[1] - y[0], x[1] - x[0])
        intercept = y[0] - slope*x[0]
        assert all(v == slope*u + intercept for u, v in zip(x, y))
        print(f"\n{name}: exact slope {slope}, exact intercept {intercept}")
        for estimator, method in METHODS:
            result = estimator(y, x, method=method)
            print(f"{estimator.__name__:12} {method:12} slope {float(result.slope)!r}"
                  f" intercept {float(result.intercept)!r}")
