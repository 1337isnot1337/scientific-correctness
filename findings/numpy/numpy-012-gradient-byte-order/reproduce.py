"""Exact line slope on the same integer grid in both byte orders."""

import sys

import numpy as np


print('NumPy', np.__version__, np.version.git_revision, 'host', sys.byteorder)
values = [0., 1., 2., 3.]
for kind in [np.int64, np.uint64]:
    for order in ['=', 'S']:
        dtype = np.dtype(kind).newbyteorder(order)
        coords = np.array([0, 1, 2, 3], dtype=dtype)
        slope = np.gradient(values, coords)
        print(dtype.str, coords.tolist(), 'observed', slope.tolist())
print('Expected for every encoding', [1.0]*4)
