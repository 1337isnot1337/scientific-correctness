# floating-mean Lomb-Scargle against an exact rational weighted least-squares fit of cos, sin and intercept
import random, warnings, numpy as np, scipy
from mpmath import mp, mpf, matrix, lu_solve
from scipy.signal import lombscargle
mp.prec=400; warnings.simplefilter("ignore"); r=random.Random(4); print(scipy.__version__)
def ref(t,y,w,f):
    t=[mpf(float(a)) for a in t]; y=[mpf(float(a)) for a in y]; w=[mpf(float(a)) for a in w]; c=[[mp.cos(mpf(float(f))*a),mp.sin(mpf(float(f))*a),mpf(1)] for a in t]
    A=matrix(3,3); b=matrix(3,1)
    for i in range(3):
        b[i]=sum(q*d[i]*v for q,d,v in zip(w,c,y))
        for j in range(3): A[i,j]=sum(q*d[i]*d[j] for q,d in zip(w,c))
    p=lu_solve(A,b); m=sum(q*v for q,v in zip(w,y))/sum(w)
    return float(1-sum(q*(v-sum(p[k]*d[k] for k in range(3)))**2 for q,d,v in zip(w,c,y))/sum(q*(v-m)**2 for q,v in zip(w,y)))
for tag,off in (("no offset",lambda:0.),("offset 1e3 to 1e6",lambda:r.choice([-1,1])*10**r.uniform(3,6)),("offset 1e8 to 1e14",lambda:r.choice([-1,1])*10**r.uniform(8,14))):
    bad=0; worst=0; out=0; N=0
    for _ in range(300):
        n=r.randint(8,20); t=np.sort([r.uniform(0,10) for _ in range(n)]); y=np.array([float(r.randint(-8,8)) for _ in range(n)]); w=np.array([r.choice([0.,1.,2.,3.]) if r.random()<.5 else 1. for _ in range(n)]); o=round(off())
        if (w>0).sum()<6 or len(set(y[w>0]))<3: continue
        y=y+o; f=np.array([r.uniform(.5,3)]); g=float(lombscargle(t,y,f,weights=w,normalize=True,floating_mean=True)); e=ref(t,y,w,f[0]); N+=1; d=abs(g-e); worst=max(worst,d if d==d else float("inf")); bad+=not d<=1e-6; out+=not -1e-9<=g<=1+1e-9
    print(tag,"differs by more than 1e-6 in",bad,"of",N,"outside [0,1]",out,"worst %.2g"%worst)
