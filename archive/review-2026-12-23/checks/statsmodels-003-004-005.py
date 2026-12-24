import random, warnings, sys, numpy as np, scipy.stats as st, statsmodels
from decimal import Decimal as D, getcontext
from mpmath import mp, mpf
warnings.simplefilter("ignore"); print(statsmodels.__version__); r=random.Random(3)
from statsmodels.stats.weightstats import DescrStatsW
from statsmodels.stats.multitest import multipletests
from statsmodels.stats.diagnostic import normal_ad, anderson_statistic
# 003 quantiles of frequency tables against literal replication
w={}; tot={}
for t in range(3000):
    n=r.randint(1,8); v=[float(r.randint(0,9)) for _ in range(n)]; f=[r.choice([0,0,1,2,3]) for _ in range(n)]
    if sum(f)==0: continue
    j=r.random()<.5; k=("zero rows" if 0 in f else "no zero rows")+(", quartiles" if j else ", j/N in floating point"); p=[0,.25,.5,.75,1] if j else [min(1/sum(f)*j,1) for j in range(sum(f)+1)]; tot.setdefault(k,0); w.setdefault(k,0)
    x=np.repeat(v,f); g=DescrStatsW(np.array(v),np.array(f)).quantile(np.array(p),return_pandas=False)
    s=np.sort(x); N=len(s); tot[k]+=1
    e=[]
    for q in p:
        h=N*q; j=round(h) 
        e.append((s[max(j-1,0)]+s[min(j,N-1)])/2 if abs(h-j)<1e-9 else s[int(np.floor(h))])
    w[k]+=not np.allclose(g,e)
print("STATSMODELS-003 tables with a wrong quantile",w,"of",tot)
# 004 Holm decisions from the adjusted p-values, exact arithmetic
getcontext().prec=50; bad={}; tt={}; nanrej=0; adj=0
for t in range(4000):
    n=r.randint(1,7); p=[float("nan") if r.random()<.25 else 10**r.uniform(-5,0) for _ in range(n)]; al=r.choice([.01,.05,.2]); m=r.choice(["holm","holm-sidak"])
    rej,cor,_,_=multipletests(p,alpha=al,method=m)
    o=sorted([i for i in range(n) if p[i]==p[i]],key=lambda i:p[i]); run=D(0); E=[False]*n; A=[np.nan]*n
    for q,i in enumerate(o):
        c=(n-q)*D(p[i]) if m=="holm" else 1-(1-D(p[i]))**(n-q); run=max(run,c); A[i]=float(min(run,D(1))); E[i]=run<=D(al)
    k="with NaN" if any(x!=x for x in p) else "finite"; tt[k]=tt.get(k,0)+1; bad[k]=bad.get(k,0)+(list(rej)!=E); nanrej+=any(rej[i] for i in range(n) if p[i]!=p[i]); adj+=not np.allclose(cor,A,rtol=1e-10,equal_nan=True)
print("STATSMODELS-004 wrong decisions",bad,"of",tt,"families rejecting a missing p-value",nanrej,"wrong adjusted p",adj)
# 005 Anderson-Darling against 60 digits
mp.dps=60; inf=w2=0; worst=0; n0=0
for t in range(80):
    rng=np.random.default_rng(t); n=int(rng.choice([50,500,2000])); y=rng.standard_normal(n); hi=float(rng.uniform(3,12)); y=np.append(y,hi if t%2 else -hi)
    s=np.sort(y); mb=float(np.mean(y)); sd=float(np.std(y,ddof=1)); z=[mpf(float(a)) for a in (s-mb)/sd]; N=len(z)
    L=[mp.log(mp.erfc(-a/mp.sqrt(2))/2) for a in z]; U=[mp.log(mp.erfc(a/mp.sqrt(2))/2) for a in z]
    e=float(-N-sum((2*i+1)*(L[i]+U[N-1-i]) for i in range(N))/N); g,pv=normal_ad(y); q=abs(g-e)/e; n0+=1; inf+=not np.isfinite(g); w2+=not q<1e-9; worst=max(worst,q if np.isfinite(q) else 0)
print("STATSMODELS-005 infinite",inf,"relative error above 1e-9",w2,"of",n0,"worst finite %.2g"%worst)
