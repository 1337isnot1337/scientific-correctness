import numpy as np
import statsmodels
from statsmodels.stats.weightstats import DescrStatsW

print(f"statsmodels development wheel {statsmodels.__version__}")
# Frequency table including levels with zero observations.
levels = np.array([1.0, 10.0, 20.0, 30.0, 100.0])
counts = np.array([0, 2, 0, 2, 0], dtype=np.intp)
probs = [0.0, 0.25, 0.5, 0.75, 1.0]
sample = np.repeat(levels, counts)
expected = np.quantile(sample, probs, method="averaged_inverted_cdf")
weighted = DescrStatsW(levels, weights=counts)
assert np.array_equal(weighted.asrepeats(), sample)
actual = weighted.quantile(probs, return_pandas=False)
print(f"replicated sample: {sample.tolist()}")
print(f"probabilities: {probs}")
print(f"expected quantiles: {expected.tolist()}")
print(f"actual quantiles:   {actual.tolist()}")

# One variable has missing values in every row carrying positive weight.
data = np.array([[np.nan, 2.0], [10.0, 15.0]])
medians = DescrStatsW(data, weights=[1, 0]).quantile([0.5], return_pandas=False)
print(f"missing-data row, expected medians: {[np.nan, 2.0]}")
print(f"missing-data row, actual medians:   {medians[0].tolist()}")
