import random, warnings, numpy as np, astropy
from astropy import units as u
from astropy.time import Time
from astropy.timeseries import TimeSeries, aggregate_downsample
warnings.simplefilter("ignore"); print(astropy.__version__)
r=random.Random(1); wrong={}; tot={}
t0=Time("2026-01-01T00:00:00")
for t in range(500):
    n=r.randint(2,14); k=r.randint(1,6); mode=r.choice(["ties on edges","distinct on edges","ties inside","random"])
    if mode=="ties on edges": ts=sorted(r.randint(0,k) for _ in range(n))
    elif mode=="distinct on edges": ts=sorted(r.sample(range(0,30),n))
    elif mode=="ties inside": ts=sorted(r.randint(0,k)+.5 for _ in range(n))
    else: ts=sorted(r.uniform(0,k) for _ in range(n))
    f=[float(r.randint(1,1000)) for _ in range(n)]
    s=TimeSeries(time=t0+np.array(ts,float)*u.day/1024,data={"f":f})
    if mode=="distinct on edges": k=r.randint(1,20)
    try:
     if r.random()<.5: o=aggregate_downsample(s,time_bin_start=t0,time_bin_size=1*u.day/1024,n_bins=k)
     else: o=aggregate_downsample(s,time_bin_start=t0+np.arange(k)*u.day/1024,time_bin_end=t0+np.arange(1,k+1)*u.day/1024)
    except Exception as e:
     kk=mode+" raises "+type(e).__name__; tot[kk]=tot.get(kk,0)+1; wrong[kk]=wrong.get(kk,0)+1; ex=(ts,f,k,str(e)[:90]); 
     if tot[kk]==1: print(kk,ex)
     continue
    g=np.ma.filled(np.ma.asarray(o["f"]),np.nan).astype(float)
    for b in range(k):
        m=[f[i] for i in range(n) if b<=ts[i]<b+1 or (b==k-1 and ts[i]==k)]; e=np.mean(m) if m else np.nan
        # the closing edge of the final bin is excluded by both versions or included: report separately
        kk=mode+(" (final bin)" if b==k-1 else ""); tot[kk]=tot.get(kk,0)+1
        wrong[kk]=wrong.get(kk,0)+(not np.isclose(g[b],e,equal_nan=True))
for k in sorted(tot): print(k,"wrong",wrong[k],"of",tot[k])
