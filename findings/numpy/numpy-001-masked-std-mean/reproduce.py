"""Compare the masked standard deviation to an exact population value."""
import inspect
import math

import numpy as np

# A masked sensor reading and two float32 readings 8 units apart.
a = np.ma.array([100_000_000, 100_000_008, 0],
                dtype=np.float32, mask=[False, False, True])
mean = a.mean(dtype=np.float64, keepdims=True)
expected = math.sqrt((4**2 + 4**2) / 2)

print(f"NumPy {np.__version__}")
print(f"MaskedArray.std source = {inspect.getsourcefile(type(a).std)}")
print(f"Precomputed float64 mean = {mean.item():.0f}")
print(f"Exact population standard deviation = {expected:.16g}")
print(f"numpy.std on unmasked values = {np.std(a.compressed(), mean=mean):.16g}")
print(f"sqrt of MaskedArray.var(mean=mean) = {math.sqrt(a.var(mean=mean)):.16g}")
print(f"numpy.std(a, mean=mean) = {np.std(a, mean=mean):.16g}")
print(f"MaskedArray.std(mean=mean) = {a.std(mean=mean):.16g}")
