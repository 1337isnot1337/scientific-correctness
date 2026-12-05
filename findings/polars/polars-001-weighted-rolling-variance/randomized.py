"""Randomized multi-scale check of weighted rolling_var against an exact reference.

Each trial builds one window of 2-8 values with a random offset and relative
spread, calls Polars' weighted rolling_var(ddof=0) and compares it with the
weighted population variance evaluated in exact rational arithmetic on the
binary values and weights Polars receives.
"""

import random
from fractions import Fraction

import numpy as np
import polars as pl


def exact_weighted_var(values, weights):
    x = [Fraction(float(v)) for v in values]
    w = [Fraction(float(v)) for v in weights]
    total = sum(w)
    mean = sum(a * b for a, b in zip(x, w)) / total
    return sum(b * (a - mean) ** 2 for a, b in zip(x, w)) / total


print("polars", pl.__version__)
for np_dtype, pl_dtype, max_exp in ((np.float64, pl.Float64, 9), (np.float32, pl.Float32, 5)):
    rng = random.Random(7)
    worst, worst_case, negative, nonfinite, trials = 0.0, None, 0, 0, 0
    while trials < 20000:
        n = rng.randint(2, 8)
        offset = 10 ** rng.uniform(-3, max_exp)
        spread = 10 ** rng.uniform(-6, 0) * offset
        values = np.array([offset + rng.uniform(-1, 1) * spread for _ in range(n)], dtype=np_dtype)
        weights = [float(np_dtype(rng.uniform(0.01, 3))) for _ in range(n)]
        ref = exact_weighted_var(values, weights)
        if ref == 0:
            continue
        trials += 1
        got = pl.Series(values, dtype=pl_dtype).rolling_var(n, weights=weights, ddof=0)[-1]
        if not np.isfinite(got):
            nonfinite += 1
            continue
        negative += got < 0
        err = abs(Fraction(got) - ref) / ref
        if err > worst:
            worst, worst_case = float(err), (values.tolist(), weights, got, float(ref))
    print(f"{pl_dtype}: {trials} windows, worst relative error {worst:.3g}, "
          f"negative {negative}, non-finite {nonfinite}")
    values, weights, got, ref = worst_case
    print(f"  worst case values={values}")
    print(f"             weights={weights} got={got!r} exact={ref!r}")
