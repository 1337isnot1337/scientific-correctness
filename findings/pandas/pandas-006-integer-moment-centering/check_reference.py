from itertools import product

import numpy as np
import pandas as pd

from reproduce import reference

spread = [1, 1, 2, 6, 10]
rows = [
    ("int64", [-(2**63) + v for v in spread]),
    ("int64", [2**63 - 11 + v for v in spread]),
    ("int64", [-(2**63), -10, 20, 10**17, 2**63 - 1]),
    ("uint64", [2**64 - 11 + v for v in spread]),
    ("uint64", [0, 1, 3, 2**63 + 2, 2**64 - 1]),
    ("Int64", [2**62 + v for v in spread]),
    ("Int64", [-(2**63) + v for v in spread]),
    ("UInt64", [2**64 - 11 + v for v in spread]),
]

counts = 0
for option, (dtype, values), ddof in product((False, True), rows, (0, 1)):
    with pd.option_context("compute.use_bottleneck", option):
        data = values.copy()
        nullable = dtype[0].isupper()
        if nullable:
            data = [pd.NA, *data[:2], pd.NA, *data[2:]]
        series = pd.Series(data, dtype=dtype)
        original = series.copy()
        expected = reference(values, ddof)
        for method, target in expected.items():
            kwargs = {"ddof": ddof} if method in {"var", "std", "sem"} else {}
            result = getattr(series, method)(**kwargs)
            assert np.asarray(result).dtype == np.float64
            np.testing.assert_allclose(result, target, rtol=2e-14, atol=1e-15)
            if nullable:
                assert pd.isna(getattr(series, method)(skipna=False, **kwargs))
            counts += 1
        pd.testing.assert_series_equal(series, original)

offsets = np.array([2**62, -(2**62)], dtype=np.int64)
data = offsets + np.array(spread, dtype=np.int64)[:, None]
for frame, axis in [(pd.DataFrame(data), 0), (pd.DataFrame(data.T), 1)]:
    for method, target in reference(spread).items():
        kwargs = {"ddof": 0} if method in {"var", "std", "sem"} else {}
        got = getattr(frame, method)(axis=axis, **kwargs).to_numpy()
        assert got.dtype == np.float64
        np.testing.assert_allclose(got, [target, target], rtol=2e-14, atol=1e-15)
        counts += len(got)

origin = pd.Timestamp("2026-01-01").value
for step in (1, 8, 128):
    for ticks in ([origin - step, origin + step],
                  [origin - step, np.iinfo(np.int64).min, origin + step]):
        for converter in (pd.to_datetime, pd.to_timedelta):
            s = pd.Series(converter(ticks, unit="ns"))
            assert s.std(ddof=0) == pd.Timedelta(step, unit="ns")
            counts += 1
assert pd.isna(pd.Series([pd.NA, pd.NA], dtype="Int64").var())
assert pd.isna(pd.Series([], dtype="int64").std())

for minimum in (2**53 - 1, 2**53, -(2**53) - 1, -(2**53)):
    series = pd.Series([minimum, minimum + 1], dtype="int64")
    assert series.var(ddof=0) == 0.25
    counts += 1

print(f"{counts} statistics agreed with exact integer references.")
print("Both axis orientations, signed and unsigned limits, missing-value")
print("propagation, and output and input types were checked.")
