from typing import reveal_type
import numpy as np
import numpy.typing as npt
from numpy.polynomial.polyutils import getdomain

unconstrained: npt.NDArray[np.complexfloating]
reveal_type(getdomain(unconstrained))
