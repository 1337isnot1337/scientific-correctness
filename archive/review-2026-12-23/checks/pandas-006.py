import random, warnings, numpy as np, pandas as pd
from mpmath import mp, mpf, sqrt
warnings.simplefilter("ignore"); mp.dps=60; print(pd.__version__)
r=random.Random(6); wrong={}; tot={}; ex={}
def ref(v,name,dd):
    n=len(v); m=mpf(sum(v))/n; M=lambda k:sum((mpf(x)-m)**k for x in v)
    if name in("var","std","sem"):
        if n-dd<=0: return None
        q=M(2)/(n-dd); return q if name=="var" else sqrt(q) if name=="std" else sqrt(q/n)
    if name=="skew":
        if n<3: return None
        return mpf(0) if M(2)==0 else mpf(n)*sqrt(n-1)/(n-2)*M(3)/M(2)**1.5
    if n<4: return None
    if M(2)==0: return mpf(0)
    return mpf(n)*(n+1)*(n-1)/((n-2)*(n-3))*M(4)/M(2)**2-mpf(3)*(n-1)**2/((n-2)*(n-3))
for t in range(1500):
    dt=r.choice(["int8","uint8","int32","int64","uint64","Int64","UInt64"]); ii=np.iinfo(dt.lower())
    reg=r.choice(["small","offset","full range"]); n=r.randint(4,12)
    if reg=="small": v=[r.randint(max(ii.min,-100),100) for _ in range(n)]
    elif reg=="offset":
        sp=min(100,ii.max//4); b=r.choice([ii.max-sp,ii.max//2]); v=[b+r.randint(0,sp) for _ in range(n)]
    else: v=[r.randint(ii.min,ii.max) for _ in range(n)]
    if len(set(v))<2: continue
    s=pd.Series(v,dtype=dt)
    if dt[0] in "IU" and r.random()<.6: s=pd.concat([s,pd.Series([pd.NA],dtype=dt)],ignore_index=True)
    dd=r.choice([0,1])
    for name in("var","std","sem","skew","kurt"):
        for frame in(False,True):
            o=s.to_frame("a") if frame else s
            g=getattr(o,name)(**({"ddof":dd} if name in("var","std","sem") else {})); g=g["a"] if frame else g; na=g is pd.NA; g=float('nan') if na else float(g)
            e=float(ref(v,name,dd)); k=(dt,reg); tot[k]=tot.get(k,0)+1
            bad=not(abs(g-e)<=1e-9*max(abs(e),1 if name in("skew","kurt") else 0)) ; wrong[k]=wrong.get(k,0)+bad
            if bad and k not in ex: ex[k]=(name,frame,g,e)
for k in sorted(tot): print(k,"wrong",wrong[k],"of",tot[k],ex.get(k,""))
for u in("s","ms","us","ns"):
    a=pd.Series(np.array(["2026-01-01"],"M8[%s]"%u)[0]+np.array([-4,4,0],"m8[%s]"%u)); a[2]=pd.NaT
    print(u,"datetime std",a.std(ddof=0),"tz",a.dt.tz_localize("UTC").std(ddof=0),"ticks expected",np.timedelta64(4,u))
