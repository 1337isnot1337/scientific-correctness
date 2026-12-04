import random

import marray
import numpy as np
from scipy import stats
from scipy.stats._stats_py import _paired_difference


rng = random.Random(6907124)
for dtype in (np.int8, np.uint8, np.int16, np.uint16, np.int32, np.uint32,
              np.int64, np.uint64):
    info = np.iinfo(dtype)
    left = [info.min, info.max, info.max - 1, info.min + 1]
    right = [info.max, info.min, info.max, info.min]
    left += [rng.randint(info.min, info.max) for _ in range(256)]
    right += [rng.randint(info.min, info.max) for _ in range(256)]
    actual = _paired_difference(np.asarray(left, dtype=dtype),
                                np.asarray(right, dtype=dtype), xp=np)
    np.testing.assert_array_equal(actual, [float(a - b) for a, b in zip(left, right)])
    print(f"{np.dtype(dtype)}: {len(left)} exact differences after float64 rounding")

# Check the public API with a masked integer pair and a batched integer input.
mxp = marray.numpy
mask = [False, False, False, True]
left = mxp.asarray([3, 5, 8, 255], dtype=mxp.uint8, mask=mask)
right = mxp.asarray([4, 7, 11, 0], dtype=mxp.uint8, mask=mask)
actual = stats.ttest_rel(left, right, alternative="less")
np.testing.assert_allclose([actual.statistic.data, actual.pvalue.data],
                           [-np.sqrt(12), 0.5 - np.sqrt(3/14)])
print("MArray uint8 with a masked pair:", actual)

left = np.asarray([[3, 5, 8], [4, 7, 11]], dtype=np.uint8)
right = left[::-1]
actual = stats.ttest_rel(left, right, axis=1, alternative="less", keepdims=True)
np.testing.assert_allclose(actual.statistic, [[-np.sqrt(12)], [np.sqrt(12)]])
np.testing.assert_array_equal(actual.df, [[2], [2]])
print("Batched uint8 with keepdims:", actual)
