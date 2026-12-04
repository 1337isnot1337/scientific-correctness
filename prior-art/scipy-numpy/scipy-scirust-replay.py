"""Replay the SciPy example in Memorithm/scirust#1644."""
import math
from fractions import Fraction

import numpy as np
import scipy
from scipy import stats

group_size = 70_000
events_in_x, events_in_y = 40_000, 30_000
events = events_in_x + events_in_y
population = 2 * group_size
x = stats.CensoredData(uncensored=np.ones(events_in_x),
                       right=np.full(group_size - events_in_x, 2.0))
y = stats.CensoredData(uncensored=np.ones(events_in_y),
                       right=np.full(group_size - events_in_y, 2.0))
expected_x = Fraction(events * group_size, population)
variance = Fraction(group_size**2 * events * (population - events),
                    population**2 * (population - 1))
expected_chi2 = (events_in_x - expected_x)**2 / variance

result = stats.logrank(x, y)
print(f"SciPy {scipy.__version__}")
print(f"Reference variance = {float(variance):.16g}, chi-square = {float(expected_chi2):.16g}")
print(f"Actual z = {result.statistic:.16g}, chi-square = {result.statistic**2:.16g}")
print(f"Matches reference: {math.isclose(result.statistic**2, float(expected_chi2))}")
