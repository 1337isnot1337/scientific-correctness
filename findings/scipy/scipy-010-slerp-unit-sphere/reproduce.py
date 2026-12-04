"""Compare returned radii and exceptions with the unit-sphere contract."""
from math import dist

import scipy
from scipy.spatial import geometric_slerp


def show(start, end):
    origin = (0,) * len(start)
    expected = ("unit-radius samples" if dist(origin, start) == dist(origin, end) == 1
                else "ValueError")
    try:
        path = geometric_slerp(start, end, [0, 0.5, 1])
        observed = f"path={path.tolist()}, radii={[dist(origin, p) for p in path]}"
    except ValueError as exc:
        observed = f"ValueError({exc})"
    print(f"{start} to {end}: expected {expected}; observed {observed}")


print(f"SciPy {scipy.__version__}")
show((2, 0), (2, 0))
show((0, 0), (0, 0))
show((2, 0), (1, 0))
show((0.6, 0.8), (0.6, 0.8))
show((1, 0), (0, 1))
