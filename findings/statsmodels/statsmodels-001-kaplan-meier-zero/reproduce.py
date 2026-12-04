from fractions import Fraction
from itertools import accumulate
from operator import mul

import statsmodels
from statsmodels.duration.survfunc import SurvfuncRight


estimate = SurvfuncRight([1, 3, 4], [1, 1, 0], entry=[0, 2, 2])
factors = (1 - Fraction(1, 1), 1 - Fraction(1, 2))
print(f"statsmodels {statsmodels.__version__}")
print(f"event times: {estimate.surv_times.tolist()}")
print(f"at risk: {estimate.n_risk.tolist()}")
print(f"actual survival: {estimate.surv_prob.tolist()}")
print(f"exact product-limit survival: {list(map(str, accumulate(factors, mul)))}")
