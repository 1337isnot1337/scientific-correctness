from fractions import Fraction

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt


fig, ax = plt.subplots()
line = ax.ecdf([2, 1, 1], weights=[1, 1e20, 1], complementary=True, compress=True)
expected = float(Fraction(1, 10**20 + 2))
print(f"Matplotlib {matplotlib.__version__}")
print(f"data coordinates: {line.get_xdata().tolist()}")
print(f"plotted probabilities: {line.get_ydata().tolist()}")
print(f"P(X > 1): actual={line.get_ydata()[-2]}, expected={expected}")
plt.close(fig)
