"""Weighted rolling variance in Polars loses its value under a common offset.

Each reference is the weighted population variance
    sum(w * (x - m)**2) / sum(w),  m = sum(w * x) / sum(w),
evaluated with exact rational arithmetic on the binary values Polars receives.
Polars documents ddof for rolling_var, but its weighted path always uses this
ddof = 0 definition (pola-rs/polars#17103), so the comparison uses ddof = 0.
"""

from fractions import Fraction

import numpy as np
import polars as pl


def exact_weighted_var(values, weights):
    x = [Fraction(float(v)) for v in values]
    w = [Fraction(float(v)) for v in weights]
    total = sum(w)
    mean = sum(a * b for a, b in zip(x, w)) / total
    return float(sum(b * (a - mean) ** 2 for a, b in zip(x, w)) / total)


def show(title, values, weights, dtype):
    s = pl.Series(values, dtype=dtype)
    k = len(weights)
    var = s.rolling_var(k, weights=weights, ddof=0).to_list()
    std = s.rolling_std(k, weights=weights, ddof=0).to_list()
    unweighted = s.rolling_var(k, ddof=0).to_list()
    print(title)
    print(f"  weights {weights}, dtype {dtype}")
    print(f"  {'end':>3}  {'rolling_var(weights)':>22}  {'rolling_std(weights)':>22}"
          f"  {'exact weighted var':>20}  {'unweighted rolling_var':>22}")
    for end in range(k - 1, len(values)):
        ref = exact_weighted_var(values[end - k + 1 : end + 1], weights)
        print(f"  {end:>3}  {var[end]!r:>22}  {std[end]!r:>22}  {ref:>20.10g}"
              f"  {unweighted[end]!r:>22}")
    print()


print("polars", pl.__version__)
print()

# Room temperature in kelvin, recorded as float32 with 0.01 K resolution.
kelvin = np.array([293.15, 293.17, 293.14, 293.16, 293.18, 293.15], dtype=np.float32)
show("Float32 temperatures (K), triangular weights", kelvin, [1.0, 2.0, 1.0], pl.Float32)

# The same data with unit weights should match the unweighted variance.
show("Float32 temperatures (K), unit weights", kelvin, [1.0, 1.0, 1.0], pl.Float32)

# Float64 values with a common offset of 1e9 and sub-unit spread.
offset = [1e9 + 0.3, 1e9 + 0.1, 1e9 + 0.2, 1e9 + 0.25]
show("Float64 values near 1e9, unit weights", offset, [1.0, 1.0, 1.0, 1.0], pl.Float64)

# Identical observations have zero variance.
show("Identical integers, weights [1, 2]", [-5.0, -5.0, -5.0], [1.0, 2.0], pl.Float64)

# Control: the same spread without the offset.
control = [0.3, 0.1, 0.2, 0.25]
show("Control without offset, unit weights", control, [1.0, 1.0, 1.0, 1.0], pl.Float64)
