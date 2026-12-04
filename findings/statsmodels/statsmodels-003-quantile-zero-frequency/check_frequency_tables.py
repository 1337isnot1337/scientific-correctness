import numpy as np
from statsmodels.stats.weightstats import DescrStatsW

rng = np.random.default_rng(1207)
probs = np.array([0, 0.25, 0.5, 0.75, 1])
for _ in range(1000):
    values = rng.integers(-50, 51, size=(12, 2)).astype(float)
    counts = rng.integers(0, 5, size=12, dtype=np.intp)
    counts[0] = 0
    counts[-1] = 1
    repeated = np.repeat(values, counts, axis=0)
    expected = np.quantile(
        repeated, probs, axis=0, method="averaged_inverted_cdf"
    )
    actual = DescrStatsW(values, counts).quantile(probs, return_pandas=False)
    np.testing.assert_array_equal(actual, expected)

print("1,000 frequency tables, covering 10,000 quantiles, agree with expanded samples.")
