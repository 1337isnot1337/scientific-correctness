import numpy as np
import sklearn
from sklearn.metrics import DistanceMetric

metric = DistanceMetric.get_metric("canberra")
s = 2.0**1022
print("scikit-learn", sklearn.__version__, "NumPy", np.__version__)
for x, y, exact in [(3.,2.,0.2),(3*s,2*s,0.2),(3*s,-2*s,1.0)]:
    print(f"({x.hex()}, {y.hex()}): {metric.pairwise([[x]], [[y]]).item()} expected {exact}")
