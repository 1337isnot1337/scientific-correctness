from fractions import Fraction as F
import random, numpy as np, warnings
warnings.simplefilter('ignore'); random.seed(4); print(np.__version__)
def c(a,b,keep,dd):
    n=len(keep); f=lambda v,k:sum((v[i][k] for i in keep),F(0))/n
    ma=(f(a,0),f(a,1)); mb=(f(b,0),f(b,1)); re=im=F(0)
    for i in keep:
        p,q=a[i][0]-ma[0],a[i][1]-ma[1]; r,s=b[i][0]-mb[0],b[i][1]-mb[1]
        re+=p*r+q*s; im+=q*r-p*s
    return complex(float(re/(n-dd)),float(im/(n-dd)))
for fn in ('cov','corrcoef'):
    bad=N=0
    for t in range(500):
        n=random.randint(4,8); g=lambda:(F(random.randint(-16,16),4),F(random.randint(-16,16),4))
        a=[g() for _ in range(n)]; b=[g() for _ in range(n)]
        mask=[random.random()<.2 for _ in range(n)]; keep=[i for i in range(n) if not mask[i]]
        if len(keep)<3: continue
        z=lambda v,dt:np.array([complex(float(p),float(q)) for p,q in v],dt); dt=random.choice([np.complex64,np.complex128])
        y=np.ma.array(z(b,dt),mask=mask)
        r=getattr(np.ma,fn)(z(a,dt),y); M=[[c(u,v,keep,1) for v in (a,b)] for u in (a,b)]
        if fn=='corrcoef':
            s=[M[0][0].real**.5,M[1][1].real**.5]
            if 0 in s: continue
            M=[[M[i][j]/s[i]/s[j] for j in (0,1)] for i in (0,1)]
        N+=1; bad+= np.ma.getmaskarray(r).any() or not np.allclose(r.data,M,rtol=1e-6,atol=1e-9)
    print(fn,'wrong',bad,'of',N)
x=np.arange(6.).reshape(2,3)**2
print(np.ma.cov(x).dtype,np.ma.cov(x.astype('f4')).dtype,np.ma.cov(x.astype(int)).dtype,np.ma.cov(x.astype(np.longdouble)).dtype,np.ma.cov(x>3).tolist(),np.ma.cov(x.astype(np.float16)).dtype)
print(np.allclose(np.ma.cov(x),np.cov(x)),np.allclose(np.ma.corrcoef(x),np.corrcoef(x)), np.ma.corrcoef(x[0]))
