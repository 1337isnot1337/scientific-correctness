"""Compare scipy.stats.logrank to the exact tied-event variance."""
import inspect
import math
from fractions import Fraction

import numpy as np
import scipy
from scipy import stats

k, excess = 40_000, 70
x = stats.CensoredData(uncensored=np.ones(k + excess),
                       right=np.full(k - excess, 2.0))
y = stats.CensoredData(uncensored=np.ones(k - excess),
                       right=np.full(k + excess, 2.0))

# At time 1, draw 2k events without replacement from 4k subjects,
# of whom 2k are in X. Time 2 has only censoring.
risk = total_events = 2 * k
population = 4 * k
variance = Fraction(risk * risk * total_events * (population - total_events),
                    population**2 * (population - 1))
expected_z = excess / math.sqrt(variance)
expected_p = math.erfc(abs(expected_z) / math.sqrt(2))
observed = stats.logrank(x, y)

print(f"SciPy {scipy.__version__}, NumPy {np.__version__}")
print(f"logrank source = {inspect.getsourcefile(stats.logrank)}")
print(f"Exact variance = {variance} = {float(variance):.16g}")
print(f"Expected z = {expected_z:.16g}, p = {expected_p:.16g}")
print(f"Actual   z = {observed.statistic:.16g}, p = {observed.pvalue:.16g}")
