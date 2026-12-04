from sklearn.metrics import matthews_corrcoef
from reproduce import reference

truth = [0, 0, 0, 1, 2]
pred = [0, 0, 1, 1, 2]
weights = [1e308] * 4 + [2.0**-1074]
print("observed", matthews_corrcoef(truth, pred, sample_weight=weights))
print("reference", reference(truth, pred, weights))
