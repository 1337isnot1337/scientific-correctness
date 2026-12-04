import numpy as np
import sklearn
from sklearn.metrics import max_error


print(f"scikit-learn {sklearn.__version__}, NumPy {np.__version__}")
for true, pred, true_type, pred_type in [
    ([1, 4], [2, 3], "uint8", "uint8"),
    ([-128], [127], "int8", "int8"),
    ([-(2**63)], [2**63 - 1], "int64", "int64"),
    ([2**60], [2**60 - 1], "int64", "int64"),
    ([2**63], [2**63 + 1], "uint64", "uint64"),
    ([2**63], [2**63 - 1], "uint64", "int64"),
]:
    expected = max(abs(a - b) for a, b in zip(true, pred))
    actual = max_error(np.array(true, dtype=true_type), np.array(pred, dtype=pred_type))
    print(f"{true_type} {true} vs {pred_type} {pred}: "
          f"actual={actual}, exact={expected}, expected float={float(expected)}")
