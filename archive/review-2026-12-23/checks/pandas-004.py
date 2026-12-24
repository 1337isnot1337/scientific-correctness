import random, warnings, numpy as np, pandas as pd
from fractions import Fraction as F
warnings.simplefilter("ignore"); print(pd.__version__)
r=random.Random(4); wrong={}; tot={}; worst={}
for t in range(3000):
    dt=r.choice(["float32","float64"]); fi=np.finfo(dt)
    regime=r.choice(["ordinary","near one","wide"])
    while True:
        if regime=="ordinary": xs=[r.uniform(-100,100) for _ in range(6)]
        elif regime=="near one": xs=[r.choice([-1,1])*r.uniform(.5,1)*2.0**-r.randint(0,fi.nmant+2) for _ in range(6)]
        else: xs=[r.uniform(-1,1)*float(fi.max) *.99 for _ in range(6)]
        x=np.unique(np.array(xs,dtype=dt))
        if len(x)==6: break
    y=np.array([np.nan]*2+[float(r.randint(-9,9)) for _ in range(2)]+[np.nan]*2)
    if y[2]==y[3]: y[3]+=1
    s=pd.Series(y,index=pd.Index(x)); assert s.index.dtype==np.dtype(dt)
    out=s.interpolate(method=r.choice(["index","values"]),fill_value="extrapolate",limit_direction="both").to_numpy()
    X=[F(float(v)) for v in x]
    for i in (0,1,4,5):
        e=F(y[2])+(X[i]-X[2])*(F(y[3])-F(y[2]))/(X[3]-X[2])
        k=(dt,regime); tot[k]=tot.get(k,0)+1
        # conditioning scale: |y| + |slope*dx|
        sc=abs(F(y[2]))+abs(F(y[3]))+abs((X[i]-X[2])*(F(y[3])-F(y[2]))/(X[3]-X[2]))
        try: fe=float(e)
        except OverflowError: fe=np.inf
        if not np.isfinite(fe): continue
        err=abs(F(float(out[i]))-e)/sc if np.isfinite(out[i]) else 9
        worst[k]=max(worst.get(k,0),float(err)); wrong[k]=wrong.get(k,0)+(err>F(1,2**46))
for k in sorted(tot): print(k,"wrong",wrong.get(k,0),"of",tot[k],"worst scaled error %.2g"%worst.get(k,0))
