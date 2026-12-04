from fractions import Fraction
import warnings

import numpy as np
import pandas as pd


def exact_mean(halflives):
    return float(1 / (1 + Fraction(1, 2) ** halflives))


examples = [
    ("at epoch", pd.date_range("1970-01-01", periods=2, freq="ns"), "1ns", 1),
    ("modern nanoseconds", pd.date_range("2026-01-01", periods=2, freq="ns"), "1ns", 1),
    (
        "half-life finer than timestamp resolution",
        np.array(["2026-01-01", "2026-01-01T00:00:00.000001"], dtype="datetime64[us]"),
        "500ns",
        2,
    ),
]

print(f"pandas {pd.__version__}, NumPy {np.__version__}")
series = pd.Series([0.0, 1.0])
for name, times, halflife, halflives in examples:
    with warnings.catch_warnings(record=True) as captured:
        warnings.simplefilter("always")
        actual = series.ewm(times=times, halflife=halflife).mean().iloc[-1]
    print(name, actual, exact_mean(halflives), [str(w.message) for w in captured])
