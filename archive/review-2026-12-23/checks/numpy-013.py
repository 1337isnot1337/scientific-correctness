from fractions import Fraction as F
import random, numpy as np, warnings, math
warnings.simplefilter('ignore'); random.seed(7); print(np.__version__)
def ref(v,c):
    n=len(v); m=[sum(z[k] for z in v)/n for k in (0,1)]
    return sum((z[0]-m[0])**2+(z[1]-m[1])**2 for z in v)/(n-c)
pairs=[(np.float16,np.float32),(np.float16,np.float64),(np.float32,np.float64),(np.complex64,np.complex128),(np.float64,None),(np.float32,None),(np.float64,np.float32),(np.float16,np.float16)]
for it,wt in pairs:
    bad=N=0
    for _ in range(400):
        n=random.randint(3,9); fi=np.finfo(it); e=random.randint(-60,60) if it is not np.float16 else random.randint(-6,12)
        if wt is None or np.finfo(wt).bits<=fi.bits: e=random.randint(-3,3)
        cx=np.issubdtype(it,np.complexfloating); v=[complex(random.uniform(-4,4)*2.**e,random.uniform(-4,4)*2.**e if cx else 0) for _ in range(n)]
        a=np.array(v if cx else [z.real for z in v],it); a[random.randrange(n)]=np.nan
        k=a[~np.isnan(a)]
        if not np.isfinite(k).all(): continue
        ex=float(ref([(F(float(z.real)),F(float(z.imag))) for z in k],1)); wf=np.finfo(wt or it)
        if not (float(wf.tiny)*10<ex<float(wf.max)/10): continue
        N+=1; r=np.nanvar(a,dtype=wt,ddof=1); s=np.nanstd(a,dtype=wt,ddof=1); tol=64*float(wf.eps)
        bad+= not (abs(float(r)/ex-1)<tol*4 and abs(float(s)/math.sqrt(ex)-1)<tol*4)
    print(it.__name__,'->',getattr(wt,'__name__',None),'wrong',bad,'of',N,'dtype',np.nanvar(np.array([1,2,np.nan],it),dtype=wt).dtype)
