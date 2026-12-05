"""Separately round-normalized terms can cross the weighted sum overflow threshold."""

import numpy as np
from scipy.spatial.distance import canberra, pdist, cdist
from check import exact

h = np.finfo(float).max
x = [3.0, np.nextafter(3.0, 4.0)]
y = [1.0, 1.0]
w = [h, h]
with np.errstate(all="ignore"):
    print("exact sum rounded to binary64:", exact(x, y, w))
    print(
        "computed:",
        canberra(x, y, w=w),
        pdist([x, y], "canberra", w=w)[0],
        cdist([x], [y], "canberra", w=w)[0, 0],
    )
