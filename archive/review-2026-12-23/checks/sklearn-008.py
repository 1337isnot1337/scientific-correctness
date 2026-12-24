from fractions import Fraction as F
import random, numpy as np, sklearn, warnings, math
from sklearn.metrics.pairwise import nan_euclidean_distances as D
from sklearn.impute import KNNImputer
warnings.simplefilter('ignore'); random.seed(3); print(sklearn.__version__)
nan=float('nan')
def ref(a,b):
    s=[F(x)-F(y) for x,y in zip(a,b) if x==x and y==y]
    return (sum(v*v for v in s)*F(len(a),len(s))) if s else None
for dt,hi in (('f8',12),('f8',160),('f4',6),('f4',25)):
    bad=nb=N=dg=0
    for t in range(500):
        f=random.randint(2,5); mk=lambda n:np.array([[nan if random.random()<.3 else (random.randint(-9,9) if random.random()<.6 else random.choice([-1,1])*10.**random.uniform(0,hi)) for _ in range(f)] for _ in range(n)],dt)
        X,Y=mk(4),mk(3)
        for A,B,O in ((X,Y,D(X,Y,squared=True)),(X,X,D(X,squared=True))):
            for i,a in enumerate(A.tolist()):
                for j,b in enumerate(B.tolist()):
                    e=ref(a,b); r=float(O[i,j]); N+=1
                    if e is None: nb+= r==r; continue
                    if e>F(float(np.finfo(dt).max)): continue
                    e=float(e); bad+= not abs(r-e)<=(1e-6 if dt=='f8' else 2e-3)*max(e,1e-300)
    print(dt,'excluded up to 1e%d'%hi,'wrong distance',bad,'missing-overlap not NaN',nb,'of',N)
bad=N=0
for _ in range(400):
    f=4; X=np.array([[nan if random.random()<.25 else (random.randint(-9,9) if random.random()<.7 else 10.**random.uniform(6,12)) for _ in range(f-1)]+[100.+k] for k in range(4)]); Q=np.array([[random.randint(-9,9) if random.random()<.5 else nan for _ in range(f-1)]+[nan]])
    ds=[ref(Q[0].tolist(),r) for r in X.tolist()]
    if any(d is None for d in ds) or sorted(ds)[0]==sorted(ds)[1] or np.isnan(X[:,:-1]).all(0).any(): continue
    N+=1; bad+= KNNImputer(n_neighbors=1).fit(X).transform(Q)[0,-1]!=100.+ds.index(min(ds))
print('imputer used the wrong donor',bad,'of',N)
