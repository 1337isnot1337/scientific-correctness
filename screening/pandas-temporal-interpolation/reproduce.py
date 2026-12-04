"""Verify interpolation separately for timestamp coordinates and measured timestamps."""
import numpy as np
import pandas as pd

print(pd.__version__, pd.__git_version__)
for day in ["1970-01-01", "2025-01-01"]:
    origin = np.datetime64(day, "ns")
    ticks = origin + np.array([0, 1, 2], dtype="timedelta64[ns]")
    by_time = pd.Series([0., np.nan, 2.], index=pd.DatetimeIndex(ticks))
    for method in ["index", "time"]:
        print(f"{day}, timestamps as index, {method}: {by_time.interpolate(method=method).iat[1]}; expected 1.0")
    observations = pd.Series(ticks)
    observations.iat[1] = pd.NaT
    result = observations.interpolate().to_numpy()[1]
    print(f"{day}, timestamps as values: {result - origin}; expected 1 nanosecond")
