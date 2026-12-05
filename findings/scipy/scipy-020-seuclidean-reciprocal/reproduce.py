import math
import warnings
from fractions import Fraction

from scipy.spatial import distance


def reference(u, v, variance):
    squared = sum(
        (Fraction(x) - Fraction(y)) ** 2 / Fraction(var)
        for x, y, var in zip(u, v, variance, strict=True)
    )
    return math.sqrt(squared)


v = [0.0]
for residual, variance in [
    (1.0, 1.0),
    (math.ldexp(1.0, -512), math.ldexp(1.0, -1024)),
    (0.0, math.ldexp(1.0, -1024)),
]:
    u, V = [residual], [variance]
    expected = reference(u, v, V)
    with warnings.catch_warnings(record=True) as captured:
        warnings.simplefilter("always", RuntimeWarning)
        actual = distance.seuclidean(u, v, V)
    pairwise = distance.cdist([u], [v], metric="seuclidean", V=V)[0, 0]
    print(f"residual={residual.hex()}, variance={variance.hex()}")
    print(f"  exact reference={expected}, seuclidean={actual}, cdist={pairwise}")
    for warning in captured:
        print(f"  {warning.category.__name__}: {warning.message}")
