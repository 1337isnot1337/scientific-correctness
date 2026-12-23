import random, warnings, numpy as np, xarray as xr
from fractions import Fraction as F
warnings.simplefilter("ignore"); print(xr.__version__)
r=random.Random(3); wrong={}; tot={}; ex={}
for t in range(4000):
    dy=r.choice(["?","i1","u1","i2","u2","i4","i8","u8","f4","f8"]); dx=r.choice(["i1","u1","i4","u4","i8","u8","f8"]); n=r.randint(2,6); reg=r.choice(["small","full"])
    def draw(d,reg):
        if d=="?": return bool(r.getrandbits(1))
        if d[0]=="f": return float(r.randint(-100,100))
        i=np.iinfo(d); return r.randint(max(i.min,-9),9) if reg=="small" else r.randint(i.min,i.max)
    y=np.array([draw(dy,reg) for _ in range(n)],dtype=dy)
    while True:
        x=[draw(dx,r.choice([reg,"small"])) for _ in range(n)]
        if len(set(x))==n: break
    x=np.array(sorted(x,reverse=r.random()<.5),dtype=dx)
    da=xr.DataArray(y,dims="x",coords={"x":x}); use=r.random()<.25
    if use: da=da.chunk({"x":2})
    X=[F(v.item()) for v in x]; Y=[F(int(v)) if dy[0]!="f" else F(float(v)) for v in y]
    seg=[(X[i+1]-X[i])*(Y[i]+Y[i+1])/2 for i in range(n-1)]; e=sum(seg); sc=sum(abs(X[i+1]-X[i])*(abs(Y[i])+abs(Y[i+1]))/2 for i in range(n-1)) or 1
    k=("y bool" if dy=="?" else "y int" if dy[0]!="f" else "y float","x "+("float" if dx[0]=="f" else "unsigned" if dx[0]=="u" else "signed"),reg)
    g1=float(da.integrate("x").compute()); g2=float(da.cumulative_integrate("x").compute()[-1]); tol=F(1,2**21) if dy=="f4" else F(1,2**49)
    tot[k]=tot.get(k,0)+1; b=any(not np.isfinite(g) or abs(F(g)-e)>tol*sc for g in(g1,g2)); wrong[k]=wrong.get(k,0)+b
    if b: ex.setdefault(k,(dy,dx,y.tolist(),x.tolist(),g1,float(e)))
for k in sorted(tot): print(k,"wrong",wrong[k],"of",tot[k],ex.get(k,"") if k[2]=="small" else "")
