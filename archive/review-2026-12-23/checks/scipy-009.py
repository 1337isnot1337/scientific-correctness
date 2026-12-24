import random, numpy as np, scipy, warnings
from fractions import Fraction as F
from scipy.spatial.distance import russellrao, pdist, cdist
from scipy.spatial import distance
warnings.simplefilter('ignore'); print(scipy.version.full_version, distance.__file__); r=random.Random(9)
for reg in("no weights","ordinary","wide","unit f2","wide f4"):
    bad=[0,0,0]; z=[0,0,0]; N=600
    for _ in range(N):
        n=r.randint(1,9) if reg!="unit f2" else r.choice([2048,3000,4096,5000]); p=r.choice([.5,.9]) if reg!="unit f2" else .9995
        x=np.array([r.random()<p for _ in range(n)]); y=np.array([r.random()<p for _ in range(n)])
        w=None if reg=="no weights" else np.array([r.uniform(.1,3) for _ in range(n)]) if reg=="ordinary" else np.array([2.0**r.randint(-80,80) for _ in range(n)]) if reg=="wide" else np.ones(n,np.float16) if reg=="unit f2" else np.array([2.0**r.randint(-40,40) for _ in range(n)],np.float32)
        W=[F(1)]*n if w is None else [F(float(v)) for v in w]; T=sum(W); e=sum(v for v,a,b in zip(W,x,y) if not(a and b))/T
        eps=F(1,2**8) if reg=="unit f2" else F(1,2**20) if reg=="wide f4" else F(1,2**49)
        got=[float(russellrao(x,y,w=w)),pdist(np.array([x,y]),"russellrao",w=w)[0],cdist([x],[y],"russellrao",w=w)[0,0]]
        for i,g in enumerate(got): bad[i]+=abs(F(float(g))-e)>eps*e; z[i]+=(g==0)!=(e==0)
    print(reg,"wrong scalar/pdist/cdist",bad,"zero for a positive value",z,"of",N)
