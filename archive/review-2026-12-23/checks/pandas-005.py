import random, warnings, numpy as np, pandas as pd
from scipy.signal import get_window
warnings.simplefilter("ignore"); print(pd.__version__)
r=random.Random(5); wrong={}; tot={}
for t in range(1500):
    n=r.randint(1,12); w=r.randint(1,6); closed=r.choice([None,"right","left","both","neither"]); center=r.random()<.4
    wt=r.choice(["boxcar","triang","hamming","blackman"]); mp=r.randint(0,w)
    v=np.array([r.choice([np.nan,1,2,3,100,-7,.5]) for _ in range(n)]); s=pd.Series(v)
    roll=s.rolling(w,win_type=wt,min_periods=mp,closed=closed,center=center)
    c=closed or "right"; off=(w-1)//2 if center else 0
    lo_i=lambda i:i+off-w+(0 if c in("left","both") else 1); hi_i=lambda i:i+off-(0 if c in("right","both") else 1)
    full=w+(c=="both")-(c=="neither")
    if full<=0: continue
    W=get_window(wt,full,fftbins=False)
    gs=roll.sum().to_numpy(); gm=roll.mean().to_numpy()
    for i in range(n):
        idx=[(j,W[j-lo_i(i)]) for j in range(lo_i(i),hi_i(i)+1) if 0<=j<n and not np.isnan(v[j])]
        if not idx and mp==0: continue
        if len(idx)<mp: es=em=np.nan
        else:
            es=sum(v[j]*q for j,q in idx); d=sum(q for j,q in idx); em=es/d if d else np.nan
        k=(c,"center" if center else "trailing"); tot[k]=tot.get(k,0)+1
        bad=not np.isclose(gs[i],es,rtol=1e-9,atol=1e-9,equal_nan=True) or not np.isclose(gm[i],em,rtol=1e-9,atol=1e-7,equal_nan=True)
        wrong[k]=wrong.get(k,0)+bad
        if bad and wrong[k]<=2 and c=="right": print("example",v,w,c,center,wt,mp,i,gs[i],es,gm[i],em)
for k in sorted(tot): print(k,"wrong",wrong[k],"of",tot[k])
