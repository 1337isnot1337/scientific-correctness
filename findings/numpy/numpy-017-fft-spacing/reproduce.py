"""The peak of this 100-second oscillation must be at +0.01 Hz."""
import platform
from fractions import Fraction

import numpy as np

print("Python", platform.python_version(), "NumPy", np.__version__, np.version.git_revision)
signal = np.array([1, 0, -1, 0] * 2)
peak = int(abs(np.fft.rfft(signal)).argmax())
expected = Fraction(peak, len(signal) * 25)
print("Peak bin", peak, "exact frequency", expected, "Hz")
for spacing in (25, np.int8(25)):
    with np.errstate(over="ignore"):
        print(type(spacing).__name__, "peak frequency", np.fft.rfftfreq(8, spacing)[peak], "Hz")
for spacing in (np.float16(10000), 2.0**1022):
    exact = 1 / (8 * Fraction(float(spacing)))
    with np.errstate(over="ignore"):
        print(type(spacing).__name__, "first positive bin", np.fft.rfftfreq(8, spacing)[1],
              "reference", float(exact))
