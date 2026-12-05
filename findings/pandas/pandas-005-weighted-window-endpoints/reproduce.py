"""Compare the aggregation with the observations in the public window iterator."""
import numpy as np
import pandas as pd
import scipy

print("pandas", pd.__version__, pd.__git_version__, "NumPy", np.__version__, "SciPy", scipy.__version__)
data = pd.Series([1., 2., 100., 4.])
for policy in ("right", "left", "both", "neither"):
    window = data.rolling(2, win_type="boxcar", min_periods=1, closed=policy)
    sample = list(window)[2]
    print(f"{policy:7} observations={sample.to_list()} "
          f"sum={window.sum().iat[2]:g} expected={sum(sample):g} "
          f"mean={window.mean().iat[2]:g} expected={sum(sample)/len(sample):g}")

changed = data.copy()
changed.iat[2] = 1000.
for s in (data, changed):
    w = s.rolling(2, win_type="boxcar", min_periods=1, closed="left")
    print(f"current observation={s.iat[2]:g} left-window sum={w.sum().iat[2]:g} expected=3")
