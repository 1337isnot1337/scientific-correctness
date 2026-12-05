from statistics import variance
import pandas as pd
print(pd.__version__,pd.__git_version__)
for data in ([1.,3.],[1.,float('nan'),3.]):
    s=pd.Series(data)
    observed=s.rolling(3,win_type='boxcar',min_periods=2).var(ddof=1).iloc[-1]
    print(data,'observed',observed,'reference',variance(s.dropna().tolist()))
