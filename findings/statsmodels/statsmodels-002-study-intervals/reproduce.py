import warnings

import numpy as np
from scipy.stats import t
import statsmodels
from statsmodels.stats.meta_analysis import combine_effects
from statsmodels.tools.sm_exceptions import InvalidTestWarning


effect = np.array([0.2, 0.5, 0.8])
variance = np.full(3, 0.04)
nobs = np.array([8, 12, 20])

results = combine_effects(effect, variance, use_t=True)
with warnings.catch_warnings(record=True) as caught:
    warnings.simplefilter("always", InvalidTestWarning)
    results.summary_frame(use_t=True)

low, high = results.conf_int_samples(use_t=True, nobs=nobs)
width = t.ppf(0.975, nobs - 1) * np.sqrt(variance)

print("statsmodels", statsmodels.__version__)
for warning in caught:
    print("initial summary:", warning.message)
for n, lo, hi, expected_lo, expected_hi in zip(
    nobs, low, high, effect - width, effect + width
):
    print(f"n={n:2}: actual [{lo:.8f}, {hi:.8f}], "
          f"expected [{expected_lo:.8f}, {expected_hi:.8f}]")
