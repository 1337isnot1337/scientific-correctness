import random, math, torch
from fractions import Fraction as F
from torch.distributions import Pareto
import torch.distributions.pareto as pp
print(torch.__version__,torch.version.git_version,pp.__file__)
r=random.Random(9)
for dt in(torch.float16,torch.bfloat16,torch.float32,torch.float64):
    fi=torch.finfo(dt); L=math.log10(fi.max)
    for reg in("ordinary","large scale","large shape","both large"):
        w={"mean":0,"variance":0}; n=0; worst={"mean":0,"variance":0}; lost=0
        for _ in range(1500):
            s=10**(r.uniform(-1,1) if reg in("ordinary","large shape") else r.uniform(L*.4,L*.98)); a=r.uniform(1.1,20) if reg in("ordinary","large scale") else 10**r.uniform(L*.4,L*.98)
            S=torch.tensor(s,dtype=dt); A=torch.tensor(a,dtype=dt); fs,fa=F(S.item()),F(A.item()); d=Pareto(S,A)
            m=None if fa<=1 else fa*fs/(fa-1); v=None if fa<=2 else fa*fs*fs/((fa-1)**2*(fa-2)); n+=1
            for nm,e in(("mean",m),("variance",v)):
                g=getattr(d,nm).item()
                if e is None: ok=g==math.inf
                elif e>F(fi.max): ok=g==math.inf or g>=fi.max*.99
                elif e<F(fi.tiny)*8: ok=math.isfinite(g) and g>=0 and abs(F(g)-e)<=F(fi.tiny)*8
                elif not math.isfinite(g): ok=False; worst[nm]=math.inf
                else: q=float(abs(F(g)-e)/e); ok=q<=8*fi.eps; worst[nm]=max(worst[nm],q)
                w[nm]+=not ok
        print(str(dt)[6:],reg,"wrong mean/variance",w["mean"],w["variance"],"of",n,"worst rel",{k:float("%.2g"%x) for k,x in worst.items()})
a=torch.tensor(3.7,dtype=torch.float64,requires_grad=True); s=torch.tensor(1.3,dtype=torch.float64,requires_grad=True)
print("gradcheck",torch.autograd.gradcheck(lambda s,a:(Pareto(s,a).mean,Pareto(s,a).variance),(s,a)))
