from fractions import Fraction as F
import random, numpy as np
random.seed(3); print(np.__version__)
np.seterr(over='ignore',under='ignore')
def one(D,span,wspan):
    e=[random.randint(-span,span) for _ in range(D)]
    edges=[]
    for k in e:
        nb=random.randint(1,3); ed=[0]
        for _ in range(nb): ed.append(ed[-1]+random.randint(1,5))
        edges.append([float(v)*2.**k for v in ed])
    m=random.randint(1,6); idx=[[random.randrange(len(ed)-1) for ed in edges] for _ in range(m)]
    s=np.array([[ (ed[i]+ed[i+1])/2 for i,ed in zip(ix,edges)] for ix in idx])
    w0=random.randint(-wspan,wspan); w=[random.randint(1,7)*2.**w0 for _ in range(m)]
    H,_=np.histogramdd(s,edges,weights=w,density=True)
    tot=sum(map(F,w)); worst=0
    for c in np.ndindex(H.shape):
        num=sum((F(w[j]) for j in range(m) if tuple(idx[j])==c),F(0)); vol=F(1)
        for ed,i in zip(edges,c): vol*=F(ed[i+1])-F(ed[i])
        ex=num/tot/vol
        try: exf=float(ex)
        except OverflowError: continue
        if exf==0 or abs(exf)<1e-300: continue
        got=float(H[c]); worst=max(worst, abs(got/exf-1) if np.isfinite(got) else np.inf)
    return worst
for D,span,ws in ((1,1,3),(3,2,3),(1,500,480),(2,500,480),(4,250,480)):
    r=[one(D,span,ws) for _ in range(400)]; print('D',D,'exp span',span,'weight span',ws,'wrong(>1e-12):',sum(v>1e-12 for v in r),'of 400; worst',max(r))
# ordinary input must be bitwise stable: hash of many ordinary results
rng=np.random.default_rng(0); import hashlib; h=hashlib.sha256()
for _ in range(200):
    a=rng.normal(size=(50,2)); h.update(np.histogramdd(a,bins=(4,5),density=True)[0].tobytes()); h.update(np.histogram(a[:,0],weights=a[:,1]**2,density=True)[0].tobytes())
    h.update(np.histogram(a[:,0].astype('f4'),density=True)[0].tobytes())
print('ordinary hash',h.hexdigest()[:16]); 
print(np.histogram([0.,1],[0,1,2],weights=[1+1j,2],density=True)[0], np.histogram([],bins=2,range=(0,1),density=True)[0], np.histogram([1.],[0,1.5,np.inf],density=True)[0])
