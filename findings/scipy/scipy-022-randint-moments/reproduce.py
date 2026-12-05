"""Discrete-uniform moments with Python integers and exact rationals."""

from fractions import Fraction

import numpy as np
import scipy
from scipy.stats import randint


def reference(low, high):
    a, b = int(low), int(high)
    d = b - a
    assert d >= 1
    mean, variance = Fraction(a + b - 1, 2), Fraction(d * d - 1, 12)
    return (
        float(mean),
        float(variance),
        0.0,
        float(-Fraction(6 * (d * d + 1), 5 * (d * d - 1))) if d > 1 else -np.inf,
    )


if __name__ == "__main__":
    print("SciPy", scipy.__version__, "NumPy", np.__version__)
    for name, a, b in [
        ("sixteen equiprobable codes", np.int8(100), np.int8(116)),
        ("unsigned 32-bit sample space", 0, 2**32),
        ("five adjacent integers above 2**53", 10**18, 10**18 + 5),
        (
            "opposite signed and unsigned endpoints",
            np.int64(-(2**63)),
            np.uint64(2**63 + 3),
        ),
    ]:
        print(name, "endpoints", int(a), int(b))
        print(
            "  actual   ",
            " ".join(f"{v:.17g}" for v in randint.stats(a, b, moments="mvsk")),
        )
        print("  reference", " ".join(f"{v:.17g}" for v in reference(a, b)))
