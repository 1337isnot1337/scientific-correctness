import random, numpy as np, scipy, warnings
from scipy.special import logsumexp
from mpmath import mp, mpf, exp, log
mp.prec=600; warnings.simplefilter('ignore'); random.seed(10); print(scipy.version.full_version)
def run(tag,ga,gb,N=1500,neg=False,skip_uf=True):
    inf=wr=sg=c=0
    for _ in range(N):
        n=random.randint(2,5); a=[ga() for _ in range(n)]; b=[gb()*(random.choice([-1,1]) if neg else 1) for _ in range(n)]; M=max(a)
        if skip_uf and min(a)-M<-700: continue
        T=[mpf(y)*exp(mpf(x)) for x,y in zip(a,b)]; S=sum(T)
        if S==0 or abs(S)<1e-6*sum(map(abs,T)): continue
        e=float(log(abs(S))); s=1 if S>0 else -1; r,q=logsumexp(a,b=b,return_sign=True); c+=1
        if not np.isfinite(r): inf+=1; continue
        wr+= abs(r-e)>1e-8*max(1,abs(e)); sg+= q!=s
    print(tag,'nonfinite',inf,'wrong',wr,'wrong sign',sg,'of',c)
run('ordinary',lambda:random.uniform(-5,5),lambda:random.uniform(0,3)); run('ordinary signed',lambda:random.uniform(-5,5),lambda:random.uniform(0,3),neg=True)
run('wide weights',lambda:random.uniform(990,1010),lambda:10**random.uniform(-300,300)); run('wide weights signed',lambda:random.uniform(990,1010),lambda:10**random.uniform(-300,300),neg=True)
run('wide weights near 0',lambda:random.uniform(-5,5),lambda:10**random.uniform(-300,300),neg=True)
print(logsumexp([1,2,-np.inf]),logsumexp([1000.,1000]),logsumexp([1,1],b=[1,-1],return_sign=True),logsumexp([0,np.inf],b=[1,2]),logsumexp([1+1j,2],b=[1,2]),logsumexp([3,1],b=[0,2]),logsumexp([-np.inf,-np.inf],b=[1,2]),logsumexp([1.,2],b=[np.inf,1]))
