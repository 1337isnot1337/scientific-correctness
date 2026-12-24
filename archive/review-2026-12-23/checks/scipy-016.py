import random, numpy as np, scipy, warnings
from scipy import stats
from mpmath import mp, mpf, exp, sqrt
mp.prec=400; warnings.simplefilter('ignore'); random.seed(7); print(scipy.version.full_version)
cnt=dict(pmf=0,cdf=0,sf=0,ppf=0,mean=0,var=0,skew=0,kurt=0);N=0;out=0;worst={k:0 for k in cnt}
def cmp(k,o,e,tol):
    e_=float(e); r=abs(float(o)-e_)/(abs(e_) if e_ else 1); bad=not r<=tol; worst[k]=max(worst[k],r if np.isfinite(r) else np.inf); return bad
for _ in range(900):
    n=random.choice([1,2,3,4,7,20,60,200]); a=10**random.uniform(-19,1.3); q=exp(-mpf(a)); w=[q**k for k in range(n)]; Z=sum(w); p=[x/Z for x in w]
    c=[];s=mpf(0)
    for x in p: s+=x; c.append(s)
    d=stats.boltzmann(a,n); K=np.arange(n); N+=1
    cnt['pmf']+=any([cmp('pmf',o,e,1e-10) for o,e in zip(d.pmf(K),p) if e>1e-290]); cnt['cdf']+=any([cmp('cdf',o,e,1e-10) for o,e in zip(d.cdf(K),c)])
    cnt['sf']+=any([cmp('sf',o,e,1e-9) for o,e in zip(d.sf(K[:-1]),[1-x for x in c[:-1]]) if e>1e-12])
    for _ in range(4):
        u=random.choice([random.random(),1-2**-random.uniform(5,52)]); e=next((k for k,v in enumerate(c) if v>=mpf(u)),n-1); near=min(abs(v-mpf(u)) for v in c)
        if near<1e-14: continue
        o=d.ppf(u); cnt['ppf']+= o!=e; out+= not 0<=o<=n-1
    m=sum(k*x for k,x in enumerate(p)); C=lambda r:sum((k-m)**r*x for k,x in enumerate(p))
    if n>1:
        mo=d.stats(moments='mvsk'); v=C(2)
        for k,o,e in zip(('mean','var','skew','kurt'),mo,(m,v,C(3)/(v*sqrt(v)),C(4)/v**2-3)):
            cnt[k]+= cmp(k,o,e,1e-8)
print('cases',N,'wrong:',cnt,'quantiles outside support',out); print('worst rel err',{k:float('%.2g'%v) for k,v in worst.items()})
print(stats.boltzmann.stats([.5,1.],[3,40],moments='mvsk'), stats.boltzmann.ppf([0,1],1.,5), stats.boltzmann(1e-17,4).rvs(5,random_state=1), stats.boltzmann.entropy(1.,5))
