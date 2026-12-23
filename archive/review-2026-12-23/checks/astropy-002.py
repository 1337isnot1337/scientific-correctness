import random, warnings, numpy as np, astropy
from fractions import Fraction as F
from astropy import units as u
from astropy.time import Time
from astropy.timeseries import TimeSeries, aggregate_downsample
warnings.simplefilter("ignore"); print(astropy.__version__)
r=random.Random(2); wrong={}; tot={}; ex={}; t0=Time("2026-01-01T00:00:00")
for t in range(700):
    dt=r.choice(["i1","u1","i2","i4","i8","f4","f8"]); q=r.random()<.5; k=r.randint(1,5); n=r.randint(1,10)
    ii=np.iinfo(dt) if dt[0]!="f" else None
    v=np.array([r.randint(ii.min//4,ii.max//4) if ii else r.randint(-1000,1000) for _ in range(n)],dtype=dt) if dt!="i8" else np.array([r.randint(-2**40,2**40) for _ in range(n)])
    if r.random()<.3 and ii: v=np.array([ii.max-r.randint(0,5) for _ in range(n)],dtype=dt) if dt!="i8" else v
    b=sorted(r.randrange(k) for _ in range(n)); 
    s=TimeSeries(time=t0+(np.array(b)+np.sort(np.array([r.uniform(.1,.9) for _ in b]))*0+.1+.8*np.arange(n)/n)*u.s,data={"f":u.Quantity(v,u.ct,dtype=v.dtype) if q else v})
    fn=r.choice([None,np.sum,np.min]); key=(dt,"quantity" if q else "column",fn.__name__ if fn else "mean")
    tot[key]=tot.get(key,0)+k
    try: o=aggregate_downsample(s,time_bin_start=t0,time_bin_size=1*u.s,n_bins=k,aggregate_func=fn)
    except Exception as e: wrong[key]=wrong.get(key,0)+k; ex.setdefault(key,type(e).__name__+": "+str(e)[:60]); continue
    col=o["f"]; 
    for j in range(k):
        m=[int(x) if ii else float(x) for x,c in zip(v,b) if c==j]
        x=col[j]; mask=np.ma.is_masked(x) or bool(np.any(getattr(x,"mask",False))); val=None if mask else getattr(x,"value",x); 
        if not m: bad=not(mask or (val is not None and np.isnan(float(val))))
        else:
            e=F(sum(map(F,m)),1)/ (len(m) if fn is None else 1) if fn is not np.min else F(min(m))
            tol=F(1,2**21) if dt=="f4" else F(1,2**51); bad=mask or abs(F(np.asarray(val).item())-e)>tol*max(abs(e),1)*(1 if fn is None or not ii else 0 if fn is not None and ii else 1)
        wrong[key]=wrong.get(key,0)+bool(bad)
        if bad: ex.setdefault(key,(m,None if mask else str(val)))
for k in sorted(tot): print(k,"wrong",wrong.get(k,0),"of",tot[k],ex.get(k,""))
