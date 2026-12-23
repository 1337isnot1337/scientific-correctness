from fractions import Fraction as F
import random, numpy as np
random.seed(6); print(np.__version__)
bad={'=':0,'S':0};N=1500
for _ in range(N):
    dt=np.dtype(random.choice([np.int16,np.int32,np.uint32,np.int64,np.uint64])); ii=np.iinfo(dt); n=random.randint(3,7)
    lo=random.choice([0,ii.min,ii.max-10**4]); xs=sorted(random.sample(range(lo,min(lo+10**4,ii.max)),n))
    if random.random()<.5: xs=xs[::-1]
    s=random.randint(-9,9); o=xs[0]; y=[float(s*(v-o)+3) for v in xs]
    for k in '=S':
        g=np.gradient(y,np.array(xs,dt).astype(dt.newbyteorder(k))); bad[k]+= not np.allclose(g,s,rtol=1e-9,atol=1e-9)
print('linear slope wrong by byte order',bad,'of',N)
