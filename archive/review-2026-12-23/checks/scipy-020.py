import random, numpy as np, scipy, warnings
from scipy.spatial.distance import seuclidean, cdist
from mpmath import mp, mpf, sqrt
mp.prec=400; warnings.simplefilter('ignore'); random.seed(11); print(scipy.version.full_version)
def run(tag,gv,gr,N=1500):
    bad=nf=c=0; w=0
    for _ in range(N):
        n=random.randint(1,4); V=[gv() for _ in range(n)]; z=[gr()*float(mp.sqrt(mpf(v))) for v in V]; o=[0.]*n
        e=float(sqrt(sum(mpf(a)**2/mpf(v) for a,v in zip(z,V)))); r=float(seuclidean(z,o,V)); c+=1; p=float(cdist([z],[o],'seuclidean',V=V)[0,0])
        nf+=not np.isfinite(r); bad+= not abs(r-e)<=1e-9*max(e,1e-300) if e>1e-290 or e==0 else 0; w+= not abs(p-e)<=1e-9*max(e,1e-300)
    print(tag,'wrong',bad,'nonfinite',nf,'; cdist wrong',w,'of',c)
run('ordinary',lambda:random.uniform(.1,9),lambda:random.uniform(-3,3)); run('variance 1e-323..1e-300',lambda:max(10**random.uniform(-323,-300),5e-324),lambda:random.choice([0,1,-2,random.uniform(-3,3)])); run('variance 1e290..1e308',lambda:10**random.uniform(290,308),lambda:random.uniform(-3,3))
for V in ([0.,1],[-1.,1],[np.nan,1]):
    try: print(V,seuclidean([1.,2],[0.,0],V),seuclidean([0.,2],[0.,0],V))
    except Exception as e: print(V,type(e).__name__,e)
print(seuclidean([1,2],[0,0],[1,4]),seuclidean(np.float32([1,2]),np.float32([0,0]),np.float32([1,4])).dtype, seuclidean([[1,2],[3,4.]],[0,0],[1,4]))
