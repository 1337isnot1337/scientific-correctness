"""Observe a remaining two-term rounding error at the binary64 overflow boundary."""
from fractions import Fraction as F
import math

import numpy as np
from scipy.spatial.distance import cdist, pdist

maximum = np.finfo(float).max
u = [0.37499999999999994, 1.5000000000000007]
v = [0.125, 0.5]
w = [maximum, maximum]
total = sum(F(weight) * abs(F(a)-F(b)) / (abs(F(a))+abs(F(b)))
            for a, b, weight in zip(u, v, w))
# The halfway point between the largest finite number and 2**1024
# rounds up under round-to-nearest, ties-to-even.
gap = (total - F(maximum)) / F(math.ulp(maximum))
print("Exact sum exceeds the largest finite float by", float(gap), "ULP")
print("Expected infinity from round-to-nearest:", gap >= F(1, 2))
print("Native pdist:", pdist([u, v], "canberra", w=w)[0])
print("Native cdist:", cdist([u], [v], "canberra", w=w)[0, 0])
