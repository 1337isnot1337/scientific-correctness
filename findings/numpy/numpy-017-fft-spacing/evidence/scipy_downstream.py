"""Measure the public NumPy-backed and packed-real SciPy frequency axes."""
from hashlib import sha256
from pathlib import Path
import platform
import numpy as np
import scipy
from scipy import fft, fftpack

signal = np.array([1, 0, -1, 0] * 2)
print("Python", platform.python_version(), "NumPy", np.__version__, "SciPy", scipy.__version__)
for transform, frequencies in ((fft.rfft, fft.rfftfreq), (fftpack.rfft, fftpack.rfftfreq)):
    peak = int(abs(transform(signal)).argmax())
    for spacing in [25, np.int8(25)]:
        with np.errstate(over="ignore"):
            label = frequencies(len(signal), d=spacing)[peak]
        print(f"{transform.__module__} peak index {peak}; {type(spacing).__name__} spacing: "
              f"{label:.17g} Hz, reference 0.01 Hz")
for name in ["fft/_helper.py", "fftpack/_helper.py"]:
    file = Path(scipy.__file__).parent / name
    print(name, "SHA256", sha256(file.read_bytes()).hexdigest())
