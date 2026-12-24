import random, numpy as np, sklearn, warnings
from sklearn.metrics import mean_poisson_deviance as mp1, mean_gamma_deviance as mp2, d2_tweedie_score, mean_tweedie_deviance
from mpmath import mp, mpf, log
mp.prec=300; warnings.simplefilter('ignore'); random.seed(1); print(sklearn.__version__)
def ref(y,p,w,k):
    s=mpf(0)
    for a,b,c in zip(y,p,w):
        a,b,c=mpf(float(a)),mpf(float(b)),mpf(float(c)); s+=c*(2*((a*log(a/b) if a else 0)-a+b) if k==1 else 2*(log(b/a)+a/b-1))
    return s/sum(mpf(float(c)) for c in w)
for dt,tol in (('f8',1e-9),('f4',2e-4)):
  for tag,g in (('close',lambda:10**random.uniform(-9 if dt=='f8' else -4,-3)),('edge 1/8',lambda:random.uniform(.1,.15)),('ordinary',lambda:random.uniform(.2,.9)),('wide',lambda:random.uniform(0,3)),('extreme ratio',None)):
    bad=[0,0];neg=[0,0];worst=[0,0];N=400
    for _ in range(N):
        n=random.randint(1,4); L=(300 if dt=='f8' else 35)
        if g is None: p=np.array([10**random.uniform(-L,L*.9) for _ in range(n)],dt); y=np.array([10**random.uniform(-L,L*.9) for _ in range(n)],dt)
        else: p=np.array([10**random.uniform(-2,3) for _ in range(n)],dt); y=(p*np.array([1+random.choice([-1,1] if tag!='wide' else [1])*g() for _ in range(n)])).astype(dt)
        w=np.array([random.randint(1,5) for _ in range(n)],float)
        if (y<=0).any(): continue
        for k,f in ((1,mp1),(2,mp2)):
            r=float(f(y,p,sample_weight=w)); e=float(ref(y,p,w,k))
            M=float(np.finfo(dt).max)
            # every per-sample loss, not only the mean, must fit the dtype for a finite result to be required
            if max(float(ref([a],[b],[1],k)) for a,b in zip(y,p))>M/10 or e>M/10: continue
            if e==0: bad[k-1]+= r!=0; continue
            er=abs(r/e-1); worst[k-1]=max(worst[k-1],er); bad[k-1]+=er>tol; neg[k-1]+=r<=0
    print(dt,tag,'wrong poisson/gamma',bad,'zero or negative',neg,'of',N,'worst %.1e %.1e'%tuple(worst))
print(mp1([0,2.],[1,2.5]),mp1([0,0.],[1e-3,2]),mean_tweedie_deviance([2,0,1.],[2,.5,1.5],power=1.5),d2_tweedie_score([1.,2,3],[1.5,2,2.5],power=1),d2_tweedie_score([1.,2,3],[1.5,2,2.5],power=2))
