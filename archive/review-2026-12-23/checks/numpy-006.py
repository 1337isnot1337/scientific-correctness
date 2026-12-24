"""Affine map parameters against exact rationals, plus evaluation of polynomials."""
from fractions import Fraction as F
import random, numpy as np
from numpy.polynomial import polyutils as pu, Polynomial, Chebyshev
random.seed(1); print(np.__version__)
def exact(o,n):
    a,b,c,d=map(F,(float(o[0]),float(o[1]),float(n[0]),float(n[1])))
    return (b*c-a*d)/(b-a),(d-c)/(b-a)
stat={}
for dt in (np.float16,np.float32,np.float64):
    p=np.finfo(dt).nmant
    worst=0;bad=0;N=4000; nonfin=0
    for _ in range(N):
        base=random.choice([0,1,-1])*2**random.randint(0,min(p,14 if dt is np.float16 else p))
        w=random.randint(1,9)
        o=np.array([base,base+w],dt); 
        s=random.choice([1,-1,2,.5,-3]); t=random.randint(-9,9)
        n=np.array([s*base+t,s*(base+w)+t],dt)
        if random.random()<.5:o=o[::-1];n=n[::-1]
        if o[0]==o[1] or not np.isfinite(o).all() or not np.isfinite(n).all(): continue
        off,scl=pu.mapparms(o,n); eo,es=exact(o,n)
        if not np.isfinite(off): nonfin+=1; continue
        err=abs(F(float(off))-eo); 
        # error in units of the largest coordinate's ulp-free relative measure: compare with eps*(|offset|)
        rel=float(err/abs(eo)) if eo else (0 if err==0 else np.inf)
        bad+= rel>4*np.finfo(dt).eps; worst=max(worst,rel)
    print(dt.__name__,'offsets off by more than 4 eps:',bad,'of',N,'worst rel',worst,'nonfinite',nonfin)
# end-to-end: fit-like use, line y=x-n through shifted window
for n in (10**6,10**8,10**9,10**12):
    q=Polynomial([-n,1],domain=[n,n+1],window=[n+1,n+2]); print(n,q([n,n+.5,n+1]))
# types that must keep working
print(pu.mapparms([0,4],[1,3]),pu.mapparms([0-1j,2+1j],[-2,2]),pu.mapparms(np.array([0,4],object),np.array([1,3],object)))
print([type(x).__name__ for x in pu.mapparms(np.array([0,4],np.float32),np.array([1,3],np.float32))],[type(x).__name__ for x in pu.mapparms([0,4],[1,3])],[type(x).__name__ for x in pu.mapparms(np.array([0,4],np.longdouble),np.array([1,3],np.longdouble))])
with np.errstate(all='ignore'): print(pu.mapparms(np.array([1e300,2e300]),np.array([1e300,3e300])), pu.mapparms(np.array([-np.inf,1.]),np.array([0.,1.])))
