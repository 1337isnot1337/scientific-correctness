from statistics import NormalDist
import warnings

import scipy
from scipy.stats import combine_pvalues


print("SciPy", scipy.__version__)
print("source revision", scipy.version.git_revision)
for p in (0.0, 1.0):
    with warnings.catch_warnings(record=True) as caught:
        warnings.simplefilter("always")
        result = combine_pvalues([p, 0.05], method="stouffer", weights=[0, 1])
    print(f"p={p:g}, weight=0: statistic={result.statistic}, pvalue={result.pvalue}")
    for warning in caught:
        print(f"{warning.category.__name__}: {warning.message}")

print(f"expected: statistic={NormalDist().inv_cdf(0.95)}, pvalue=0.05")
