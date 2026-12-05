from itertools import product
from pickle import dumps, loads

import array_api_strict as strict
import numpy as np
from sklearn import config_context
from sklearn.naive_bayes import GaussianNB

from reproduce import reference

batches = [
    ([0, 2, 8, 10], [0, 0, 1, 1], [1, 2, 4, 1]),
    ([-8, 8], [0, 0], [2, 1]),
    ([9, 10], [1, 1], [1, 3]),
    ([-3, 3, 11, 15], [0, 0, 1, 1], [4, 2, 2, 1]),
]

checked = 0
for xp, dtype_name, smoothing in product(
    (np, strict), ("float32", "float64"), (0, 1e-9, 0.1)
):
    dtype = getattr(xp, dtype_name)
    tol = 3e-5 if dtype_name == "float32" else 2e-14
    with config_context(array_api_dispatch=xp is strict):
        clf = GaussianNB(var_smoothing=smoothing)
        rows, labels, all_weights = [], [], []
        classes = xp.asarray([0, 1], dtype=xp.int64)
        for batch_idx, (batch, y, weights) in enumerate(batches):
            X = xp.asarray([[x] for x in batch], dtype=dtype)
            y_array = xp.asarray(y, dtype=xp.int64)
            sample_weight = xp.asarray(weights, dtype=dtype)
            old_var = getattr(clf, "var_", None)
            clf.partial_fit(X, y_array, classes=classes, sample_weight=sample_weight)
            if old_var is not None:
                assert clf.var_ is old_var
            rows.extend(batch)
            labels.extend(y)
            all_weights.extend(weights)
            for probe in (1., 5., 8., 11.):
                var, proba = reference(rows, labels, batch, smoothing, probe, all_weights)
                pred = clf.predict_proba(xp.asarray([[probe]], dtype=dtype))
                np.testing.assert_allclose(np.asarray(clf.var_)[:, 0], var, rtol=tol)
                np.testing.assert_allclose(np.asarray(pred)[0], proba, rtol=tol,
                                           atol=tol * 1e-2)
                assert clf.var_.dtype == dtype
                checked += 1
            if batch_idx == 0:
                clf = loads(dumps(clf))

print(f"{checked} variance and probability comparisons agreed with the reference.")
print("NumPy and Array API Strict, float32/64, weighted batches, and pickle resume.")
