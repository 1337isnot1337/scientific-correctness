from statistics import median

import numpy as np
import sklearn
from sklearn.metrics import max_error, median_absolute_error


def show(label, observed, predicted):
    residuals = [abs(int(a) - int(b)) for a, b in zip(observed, predicted, strict=True)]
    print(f"{label} ({observed.dtype}, {predicted.dtype})")
    print(
        f"  Exact residuals {residuals}, median {median(residuals)}, max {max(residuals)}"
    )
    for metric in (median_absolute_error, max_error):
        forward = metric(observed, predicted)
        reverse = metric(predicted, observed)
        print(f"  {metric.__name__}: forward {forward}, reverse {reverse}")


print(f"scikit-learn {sklearn.__version__}")
show(
    "Unsigned bytes",
    np.array([0, 2, 4], dtype=np.uint8),
    np.array([2, 5, 9], dtype=np.uint8),
)
show(
    "Signed bytes",
    np.array([100, -128], dtype=np.int8),
    np.array([-100, 0], dtype=np.int8),
)
show(
    "Mixed 64-bit inputs around the signed limit",
    np.array([2**63 + 1], dtype=np.uint64),
    np.array([2**63 - 1], dtype=np.int64),
)
show(
    "Adjacent signed 64-bit values",
    np.array([2**63 - 2], dtype=np.int64),
    np.array([2**63 - 1], dtype=np.int64),
)
