import warnings

import pandas as pd


series = pd.Series([2**60, 2**60 + 1, 2**60 + 2], dtype="int64")
order = pd.Series([1, 2, 3])
frame = pd.DataFrame({"integer": [2**53, 2**53 + 1, 2**53 + 2],
                      "other": [3.0, 2.0, 1.0]})
print(f"pandas {pd.__version__}")
for method in ("spearman", "kendall"):
    with warnings.catch_warnings(record=True) as caught:
        warnings.simplefilter("always")
        series_corr = series.corr(order, method=method)
    frame_corr = frame.corr(method=method).loc["integer", "other"]
    print(f"Series {method}: actual={series_corr}, expected=1.0")
    print(f"DataFrame {method}: actual={frame_corr}, expected=-1.0")
    for warning in caught:
        print(f"  {warning.category.__name__}: {warning.message}")
