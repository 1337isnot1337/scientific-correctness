import random, numpy as np, warnings
from mpmath import mp, mpf, sqrt
warnings.simplefilter('ignore'); mp.prec=400; print(np.__version__, np.__file__)
r=random.Random(9)
for dt,ft in((np.complex64,np.float32),(np.complex128,np.float64),(np.clongdouble,np.longdouble)):
    fi=np.finfo(ft); E0,E1=fi.minexp-fi.nmant,fi.maxexp
    for reg,lo,hi in(("ordinary",-20,20),("top of range",E1-3,E1),("subnormal",E0,fi.minexp+2),("any",E0,E1)):
        bad=0; n=1500; worst=0
        z=np.zeros(n,dt); 
        for i in range(n):
            e=r.randint(lo,hi-1) 
            a=np.ldexp(ft(r.choice([-1,1])*r.uniform(.5,1)),e+1 if e+1<=E1 else E1); b=np.ldexp(ft(r.choice([-1,1])*r.uniform(.5,1)),r.randint(max(E0,e-10),min(e+1,E1)))
            z.real[i]=a; z.imag[i]=b
        s=np.sign(z)
        f=lambda v:(lambda m,q:mpf(m)/mpf(q))(*np.longdouble(v).as_integer_ratio()) if np.isfinite(v) else mpf('inf')
        for x,y in zip(z,s):
            a,b=f(x.real),f(x.imag)
            if a==0 and b==0: continue
            h=sqrt(a*a+b*b)
            if not(np.isfinite(y.real) and np.isfinite(y.imag)): bad+=1; continue
            d=max(abs(f(y.real)-a/h),abs(f(y.imag)-b/h)); worst=max(worst,float(d)); bad+=d>8*mpf(2)**-fi.nmant
        print(dt.__name__,reg,"wrong",bad,"of",n,"worst abs error %.2g"%worst)
print([np.sign(np.array(v,np.complex128)).item() for v in(0,3-4j,complex(np.inf,1),complex(np.inf,np.inf),complex(np.nan,1),-0.0,5e-324)])
