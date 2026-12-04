"""Masked complex covariance compared with the exact unit-phase example."""
import warnings

import numpy as np


def show(label, function, *args):
    with warnings.catch_warnings(record=True) as seen:
        warnings.simplefilter("always")
        result = function(*args)
    print(label, np.ma.asarray(result).tolist(), "warnings",
          sorted({w.category.__name__ for w in seen}))


print("NumPy", np.__version__, "commit", np.version.git_revision)
u = np.array([0., 1., 2.])
z = np.array([u, 1j*u])
# Centered sequences are (-1, 0, 1) and (-i, 0, i).
# Sum of products with conjugation divided by 2 gives:
print("Exact covariance and correlation", [[1, -1j], [1j, 1]])
show("NumPy cov", np.cov, z)
show("Masked cov", np.ma.cov, z)
show("Masked corrcoef", np.ma.corrcoef, z)
show("Masked variance of the imaginary signal", np.ma.cov, z[1])
# Split inputs. The mask on y excludes the last observation from both inputs.
x = np.array([0., 1., 2., 15.])
y = np.ma.array([0, 1j, 2j, 100j], mask=[False, False, False, True])
show("Mixed real/complex masked cov", np.ma.cov, x, y)
show("Mixed real/complex masked corrcoef", np.ma.corrcoef, x, y)
