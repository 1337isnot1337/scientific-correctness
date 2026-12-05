from fractions import Fraction
from statistics import median
import numpy as np
from importlib.metadata import version
from scipy.stats import median_abs_deviation
from statsmodels.robust.scale import mad
print("NumPy",np.__version__,"SciPy",version('scipy'),"statsmodels",version('statsmodels'))
a=2**60
for dtype in [np.int64,np.uint64]:
 x=np.array([a-1,a,a+1],dtype=dtype)
 exact=[Fraction(int(t)) for t in x]; ctr=median(exact)
 print(dtype.__name__,'median exactly correct:',int(np.median(x))==ctr,
       'absolute deviations:',np.abs(x-np.median(x)).tolist(),
       'SciPy:',float(median_abs_deviation(x)), 'statsmodels c=1:', float(mad(x,c=1)),
       'exact:',median([abs(i-ctr) for i in exact]))
