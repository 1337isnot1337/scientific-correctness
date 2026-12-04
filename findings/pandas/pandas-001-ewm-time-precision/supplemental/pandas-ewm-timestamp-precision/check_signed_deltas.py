from itertools import product
import random

import numpy as np
from pandas.core.window.ewm import _calculate_deltas

seeded = random.Random(0)
modern = 1_767_225_600_000_000_000
ticks = [
    -(2**63) + 1, -(2**63) + 2, -(2**62), -2, -1, 0, 1, 2, 2**62,
    modern, modern + 1, 2**63 - 2, 2**63 - 1,
] + [seeded.randrange(-(2**63) + 1, 2**63) for _ in range(32)]
pairs = list(product(ticks, repeat=2))
times = np.array(pairs, dtype="int64").ravel().view("datetime64[ns]")
for halflife in (1, 100, 2**62):
    actual = _calculate_deltas(times, f"{halflife}ns")[::2]
    expected = np.array([float(end - start) / float(halflife) for start, end in pairs])
    np.testing.assert_array_equal(actual, expected)
print(f"{len(pairs) * 3} signed timestamp differences match exact integer subtraction before scaling.")
