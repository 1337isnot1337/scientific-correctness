from statistics import median
from timeit import repeat
import numpy as np

for name, x, period in [('integer period', 10**18+np.arange(100000), 360.),
                        ('fractional period', 10**18+np.arange(100000), 2.5),
                        ('float query', np.linspace(0, 10000, 100000), 360.)]:
    xp = np.linspace(0., period, 100, endpoint=False)
    fp = np.cos(2*np.pi*xp/period)
    duration = median(repeat(lambda: np.interp(x, xp, fp, period=period), repeat=7, number=3))/3
    print(name, f"{duration*1000:.3f} ms")
