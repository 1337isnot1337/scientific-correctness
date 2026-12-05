from collections.abc import Sequence
from typing import assert_type
import numpy as np
import numpy.typing as npt
from numpy.polynomial.polyutils import getdomain

standard: Sequence[np.complex64 | complex]
extended: Sequence[np.clongdouble]
mixed: Sequence[np.complex64 | np.clongdouble]
standard_array: npt.NDArray[np.complex64 | np.complex128]
extended_array: npt.NDArray[np.clongdouble]
assert_type(getdomain(standard), npt.Array1D[np.complex128])
assert_type(getdomain(extended), npt.Array1D[np.clongdouble])
assert_type(getdomain(mixed), npt.Array1D[np.complex128 | np.clongdouble])
assert_type(getdomain(standard_array), npt.Array1D[np.complex128])
assert_type(getdomain(extended_array), npt.Array1D[np.clongdouble])
