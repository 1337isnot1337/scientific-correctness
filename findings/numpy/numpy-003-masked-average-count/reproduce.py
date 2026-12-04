import warnings

import numpy as np


print("NumPy", np.__version__)
print("source revision", np.version.git_revision)

tile = np.ma.array(np.full((256, 256), 0.5, dtype=np.float16))
with warnings.catch_warnings(record=True) as caught:
    warnings.simplefilter("always")
    mean, count = np.ma.average(tile, returned=True)
print(f"tile mean={mean}, returned count={count}, count dtype={count.dtype}")
print(f"expected tile mean=0.5, count={256 * 256}")
for warning in caught:
    print(f"{warning.category.__name__}: {warning.message}")

rows = np.ma.array([[1, 2, 3], [4, 5, 6]],
                   mask=[[False, False, False], [False, True, False]])
try:
    mean, count = np.ma.average(rows, axis=1, returned=True, keepdims=True)
    print(f"row means={mean.tolist()}, counts={count.tolist()}")
except ValueError as error:
    print(f"{type(error).__name__}: {error}")
print("expected row means=[[2.0], [5.0]], counts=[[3.0], [2.0]]")
