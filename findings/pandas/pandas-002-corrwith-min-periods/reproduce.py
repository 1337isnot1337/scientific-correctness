import numpy as np
import pandas as pd


left = pd.DataFrame({"a": [1, 2, 3, np.nan], "b": [1, 2, 3, 4]})
right = pd.DataFrame({"a": [10, 20, np.nan, 40], "b": [10, 20, 30, np.nan]})
print("pandas", pd.__version__, pd.__git_version__)
print("complete pairs:", (left.notna() & right.notna()).sum().to_dict())

for method in ("pearson", "spearman", "kendall"):
    actual = left.corrwith(right, method=method, min_periods=3)
    print(f"{method}: actual={actual.to_dict()}, expected={{'a': nan, 'b': 1.0}}")
