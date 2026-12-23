from fractions import Fraction as F
import random, numpy as np
random.seed(2); print(np.__version__)
def ref(x,f,a):
    w=[p*q for p,q in zip(f,a)]; s=sum(w); m=sum(p*q for p,q in zip(w,x))/s
    d=s-sum(p*q for p,q in zip(w,a))/s
    return sum(p*(q-m)**2 for p,q in zip(w,x))/d if d>0 else None
mut=bad=0;N=600
for _ in range(N):
    n=random.randint(3,7);x=[F(random.randint(-20,20),4) for _ in range(n)];f=[F(random.randint(1,4)) for _ in range(n)];a=[F(random.randint(1,8),4) for _ in range(n)]
    e=ref(x,f,a)
    if e is None: continue
    ff=np.array([float(v) for v in f]);aa=np.array([float(v) for v in a]);f0,a0=ff.copy(),aa.copy();xx=np.array([float(v) for v in x])
    for _ in range(2):
        r=float(np.cov(xx,fweights=ff,aweights=aa))
        bad+= abs(r-float(e))>1e-12*max(1,abs(float(e)))
    mut+= not (np.array_equal(ff,f0) and np.array_equal(aa,a0))
print('mutated',mut,'wrong values',bad,'of',2*N)
