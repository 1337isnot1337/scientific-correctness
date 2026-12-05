from sklearn.metrics import davies_bouldin_score
import numpy as np
from timeit import repeat

rng = np.random.default_rng(1723)
for n, d, k in ((10000, 8, 5), (100000, 20, 10), (2000, 10, 200), (20000, 16, 50)):
    X = rng.normal(size=(n, d))
    y = np.arange(n) % k
    print(
        (n, d, k),
        "median seconds:",
        round(
            np.median(repeat(lambda: davies_bouldin_score(X, y), number=1, repeat=5)), 5
        ),
    )
