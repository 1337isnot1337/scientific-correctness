import numpy as np, random, scipy
from scipy.spatial import geometric_slerp
print(scipy.version.full_version); random.seed(1); rng=np.random.default_rng(1)
acc=rej=unit_bad=0
for _ in range(500):
    d=random.randint(2,5); v=rng.normal(size=d); r=random.choice([0,.3,.9999,1.0001,2,1e6]); p=v/np.linalg.norm(v)*r
    try: geometric_slerp(p,p,[0,.5,1]); acc+=1
    except ValueError: rej+=1
for _ in range(500):
    d=random.randint(2,5); v=rng.normal(size=d); p=v/np.linalg.norm(v); t=rng.random(4)
    out=geometric_slerp(p,p,t); unit_bad+= not (out.shape==(4,d) and np.array_equal(out,np.tile(p,(4,1))))
print('coincident off-sphere accepted',acc,'rejected',rej,'; coincident unit points altered',unit_bad)
print(geometric_slerp([1,0],[1,0],0.5).shape, geometric_slerp([1,0],[0,1],[0,.5]).tolist())
