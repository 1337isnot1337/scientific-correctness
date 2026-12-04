import numpy as np
import pandas as pd

print(f"pandas development wheel {pd.__version__} ({pd.__git_version__})")
values = pd.Series([0.0, 1.0])
modern_tick = pd.Timestamp("2026-01-01").value
for name, ticks, halflife_ticks in (
    ("epoch control", [0, 1], 1),
    ("modern timestamps", [modern_tick, modern_tick + 1], 1),
    ("difference wider than int64", [-(2**62), 2**62], 2**62),
):
    times = np.array(ticks, dtype="int64").view("datetime64[ns]")
    halflife = pd.Timedelta(halflife_ticks, unit="ns")
    elapsed = ticks[1] - ticks[0]  # exact Python integer subtraction
    old_weight = 0.5 ** (elapsed / halflife_ticks)
    for adjust in (True, False):
        expected = 1 / (1 + old_weight) if adjust else 1 - old_weight
        actual = values.ewm(times=times, halflife=halflife, adjust=adjust).mean().iloc[-1]
        print(f"{name}, adjust={adjust}: expected {expected:.16g}, actual {actual:.16g}")
