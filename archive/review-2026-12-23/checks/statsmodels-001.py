import random, warnings, numpy as np, statsmodels
from fractions import Fraction as F
from statsmodels.duration.survfunc import SurvfuncRight
warnings.simplefilter("ignore"); print(statsmodels.__version__); r=random.Random(1)
for reg in("no entry","entry","entry, weights"):
    rise=bad=nf=0; N=4000; n0=0
    for _ in range(N):
        n=r.randint(2,9); en=[r.randint(0,4) for _ in range(n)] if "entry" in reg and reg!="no entry" else None
        t=[(e if en else 0)+r.randint(1,5) for e in (en or [0]*n)]; s=[int(r.random()<.7) for _ in range(n)]; w=[r.choice([.1,.2,.3,.7,1.]) for _ in range(n)] if "weights" in reg else None
        if not any(s): continue
        n0+=1; f=SurvfuncRight(np.array(t),np.array(s),entry=None if en is None else np.array(en),freq_weights=None if w is None else np.array(w)); sp=f.surv_prob
        W=[F(repr(v)) for v in w] if w else [F(1)]*n; S=F(1); E=[]
        for u in sorted({a for a,b in zip(t,s) if b}):
            R=sum(q for q,a,e in zip(W,t,en or [-1]*n) if a>=u and e<u); d=sum(q for q,a,b in zip(W,t,s) if a==u and b); S*=1-d/R; E.append(float(S))
        nf+=not np.all(np.isfinite(sp)); rise+=bool(np.any(np.diff(sp)>1e-300)); bad+=len(sp)!=len(E) or not np.allclose(sp,E,rtol=1e-9,atol=0)
    print(reg,"survival rises",rise,"nonfinite",nf,"differs from the exact product limit",bad,"of",n0)
