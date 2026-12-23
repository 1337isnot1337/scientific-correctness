from fractions import Fraction as F
import random, numpy as np, scipy, warnings
from scipy import stats
warnings.simplefilter('ignore'); random.seed(5); print(scipy.version.full_version)
def ref(x,w,al):
    # exact weighted expectile: piecewise linear increasing balance function
    xs=sorted(set(x)); g=lambda t:sum(wi*(al if v>t else 1-al)*(t-v) for v,wi in zip(x,w))
    for l,h in zip(xs,xs[1:]):
        if g(l)<=0<=g(h):
            A=sum(wi*(al if v>=h else 1-al) for v,wi in zip(x,w)); B=sum(wi*(al if v>=h else 1-al)*v for v,wi in zip(x,w)); return B/A
    return xs[0]
def run(tag,g,dt,N=300):
    bad=nan=ends=0
    for _ in range(N):
        n=random.randint(2,6); x=np.array([g() for _ in range(n)],dt); w=[random.randint(1,5) for _ in range(n)]; al=F(random.randint(1,15),16)
        X=[F(float(v)) for v in x]
        if len(set(X))<2: continue
        e=ref(X,[F(v) for v in w],al); r=stats.expectile(x,float(al),weights=np.array(w,dt)); fi=np.finfo(dt)
        if not np.isfinite(r): nan+=1; continue
        err=abs(F(float(r))-e); tol=32*F(float(fi.eps))*(max(X)-min(X))+2*F(float(np.spacing(abs(r))))+F(float(fi.smallest_subnormal))*2
        b=err>tol; bad+=b; ends+= b and (F(float(r)) in (min(X),max(X)))
    print(tag,np.dtype(dt).name,'wrong',bad,'(returned an extreme',ends,') nonfinite',nan,'of',N)
for dt in ('f4','f8'):
    p=23 if dt=='f4' else 52; big=1e37 if dt=='f4' else 1e307; sm=1e-36 if dt=='f4' else 1e-306
    run('ordinary',lambda:random.uniform(-10,10),dt); run('offset 2^%d'%(p+2),lambda:float(2**(p+2)+8*random.randint(0,60)),dt)
    run('offset 2^%d'%(p-8),lambda:float(2**(p-8)+random.randint(0,60)),dt); run('tiny',lambda:sm*random.randint(0,60),dt); run('huge',lambda:big*random.uniform(-15,15),dt); run('scale 1e-12',lambda:1e-12*random.randint(-30,30),dt)
print(stats.expectile([1.,2,np.nan]),stats.expectile([3.,3,3]),stats.expectile([-np.inf,1,2]),stats.expectile([[1.,2,4],[3,3,9]],.3,axis=1),stats.expectile([1,2,4],0.2,weights=[1,0,3]))
