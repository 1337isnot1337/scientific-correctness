from fractions import Fraction
from math import sqrt

import numpy as np
import pandas as pd


def reference(values, ddof=0):
    """Calculate moments from the exact stored integer samples."""
    values = list(map(int, values))
    n = len(values)
    mean = Fraction(sum(values), n)
    deviations = [v - mean for v in values]
    m2, m3, m4 = [sum(d**p for d in deviations) / n for p in (2, 3, 4)]
    var = float(m2 * n / (n - ddof))
    skew = sqrt(n * (n - 1)) / (n - 2) * float(m3) / float(m2)**1.5
    kurt = Fraction(n - 1, (n - 2) * (n - 3)) * (
        (n + 1) * (m4 / m2**2 - 3) + 6
    )
    return dict(var=var, std=sqrt(var), sem=sqrt(var / n), skew=skew, kurt=float(kurt))


def main():
    print(f"pandas {pd.__version__}, NumPy {np.__version__}")
    origin = pd.Timestamp("2026-01-01").value
    ticks = [origin - 4, np.iinfo(np.int64).min, origin + 4]
    for series in (
        pd.Series(pd.to_datetime(ticks, unit="ns")),
        pd.Series(pd.to_datetime(ticks, unit="ns", utc=True)),
        pd.Series(pd.to_timedelta(ticks, unit="ns")),
    ):
        observed = series.std(ddof=0)
        print(f"{series.dtype}: std {observed}, expected {pd.Timedelta(4, unit='ns')}")

    data = [1, 1, 2, 6, 10]
    expected = reference(data)
    for dtype, offset in [
        ("int64", 0), ("int64", 2**62), ("uint64", 2**63),
        ("Int64", -(2**63)), ("UInt64", 2**64 - 11),
    ]:
        values = [v + offset for v in data]
        if dtype[0].isupper():
            values.insert(1, pd.NA)
        series = pd.Series(values, dtype=dtype)
        print(f"{dtype}, offset {offset}")
        for name, target in expected.items():
            kwargs = {"ddof": 0} if name in {"var", "std", "sem"} else {}
            observed = getattr(series, name)(**kwargs)
            print(f"  {name} {observed}, expected {target:.16g}")


if __name__ == "__main__":
    main()
