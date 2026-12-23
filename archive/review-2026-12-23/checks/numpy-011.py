from fractions import Fraction as F
import random, numpy as np, warnings
from mpmath import mp, mpf, sqrt
mp.prec=300; random.seed(5); warnings.simplefilter('ignore'); print(np.__version__)
for dt,rt in ((np.complex64,np.float32),(np.complex128,np.float64)):
    mx=float(np.finfo(rt).max); wrong=fp=0;N=6000;amb=0; small=0
    for _ in range(N):
        big=random.random()<.7; sc=mx*random.uniform(.5,.999) if big else 10**random.uniform(-3,30)
        y=complex(sc*random.uniform(-1,1),sc*random.uniform(-1,1)); f=10**random.uniform(-7,.5)
        rt_=random.choice([1e-5,1e-3,.1,1.])
        x=complex(y.real*(1+f*random.uniform(-1,1)),y.imag*(1+f*random.uniform(-1,1)))
        a=np.array([x],dt);b=np.array([y],dt)
        if not (np.isfinite(a).all() and np.isfinite(b).all()): continue
        X,Y=complex(a[0]),complex(b[0]); d=sqrt((mpf(X.real)-mpf(Y.real))**2+(mpf(X.imag)-mpf(Y.imag))**2); tol=mpf(1e-8)+mpf(rt_)*sqrt(mpf(Y.real)**2+mpf(Y.imag)**2)
        if abs(d/tol-1)<mpf(1e-3 if dt is np.complex64 else 1e-9): amb+=1; continue
        e=bool(d<=tol); r=bool(np.isclose(a,b,rtol=rt_)[0]); wrong+= r!=e; fp+= r and not e; small+= (r!=e) and not big
    print(dt.__name__,'wrong',wrong,'(accepted distant',fp,', ordinary scale',small,') of',N-amb)
print(np.isclose(3e8+0j,3e8+1j),np.isclose([1+1j,np.inf,complex(np.inf,np.nan),np.nan],[1+1j,np.inf,complex(np.inf,np.nan),np.nan],equal_nan=True),np.isclose(np.array([1,2]),np.array([1,3])), type(np.isclose(1j,1j)))
