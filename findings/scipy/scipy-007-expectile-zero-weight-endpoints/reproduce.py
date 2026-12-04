import numpy as np
import scipy
from scipy.stats import expectile


values = np.array([0., 2., 5., 9.])
weights = np.array([0, 1, 2, 0])
expanded = np.repeat(values, weights)

print(f"SciPy {scipy.__version__}")
print(f"Expanded sample: {expanded.tolist()}")
for alpha, expected in [(0, expanded.min()), (1, expanded.max())]:
    actual = expectile(values, alpha, weights=weights)
    print(f"alpha={alpha}: actual={actual}, expected={expected}")
