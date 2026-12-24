import random, numpy as np, sklearn, warnings
from fractions import Fraction as F
from mpmath import mp, mpf, sqrt
from sklearn.metrics import matthews_corrcoef as mcc
warnings.simplefilter("ignore"); mp.prec=3000; print(sklearn.__version__); r=random.Random(55)
def q(f): return mpf(f.numerator)/mpf(f.denominator)
def ref(t,p,w):
    L=sorted(set(t)|set(p)); C={(a,b):F(0) for a in L for b in L}
    for a,b,v in zip(t,p,w): C[a,b]+=F(v)
    N=sum(C.values()); R={a:sum(C[a,b] for b in L) for a in L}; S={b:sum(C[a,b] for a in L) for b in L}
    cov=N*sum(C[a,a] for a in L)-sum(R[a]*S[a] for a in L); A=N*N-sum(R[a]**2 for a in L); B=N*N-sum(S[a]**2 for a in L)
    return mpf(0) if A==0 or B==0 else q(cov)/sqrt(q(A)*q(B))
for reg in("unit weights","ordinary","rare class","wide scale","integer counts"):
    bad=nan=0; worst=0; n0=600
    for _ in range(n0):
        k=r.randint(2,4); n=r.randint(3,9)
        if reg=="rare class":
            t=[0]+[1]*(n-1); p=[r.choice([0,0,1])]+[r.choice([1,1,1,0]) for _ in range(n-1)]; w=[2.0**-r.randint(40,300)]+[r.uniform(.5,2) for _ in range(n-1)]
        else:
            t=[r.randrange(k) for _ in range(n)]; p=[a if r.random()<.6 else r.randrange(k) for a in t]
            w=[1.]*n if reg=="unit weights" else [r.uniform(.1,3) for _ in range(n)] if reg=="ordinary" else [r.uniform(1,2)*2.0**r.randint(-300,300) for _ in range(n)] if reg=="wide scale" else [r.randint(1,2**40) for _ in range(n)]
        g=float(mcc(t,p,sample_weight=np.array(w))); e=float(ref(t,p,w)); nan+=not np.isfinite(g); d=abs(g-e); bad+=not d<1e-12; worst=max(worst,d if d==d else 0)
    print(reg,"wrong",bad,"nonfinite",nan,"of",n0,"worst abs error %.2g"%worst)
