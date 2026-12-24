from fractions import Fraction as F
import random, numpy as np, scipy, itertools, math
from scipy import stats
random.seed(8); print(scipy.version.full_version)
def w1(u,v):  # equal sizes and unit masses: match sorted points
    return sum(abs(a-b) for a,b in zip(sorted(u),sorted(v)))/F(len(u))
def en(u,v):
    e=lambda a,b:F(sum(abs(x-y) for x in a for y in b),len(a)*len(b)); return math.sqrt(2*e(u,v)-e(u,u)-e(v,v))
def run(tag,g,mk,N=250,nd=True):
    b=[0,0,0]
    for _ in range(N):
        n=random.randint(1,5); u=[g() for _ in range(n)]; v=[g() for _ in range(n)]
        e=float(w1(u,v)); r=float(stats.wasserstein_distance(mk(u),mk(v))); b[0]+=abs(r-e)>1e-9*max(1,e)
        e=en(u,v); r=float(stats.energy_distance(mk(u),mk(v))); b[1]+=abs(r-e)>1e-6*max(1,e)
        if n<=4 and nd:
            U=[(a,random.randint(0,9)) for a in u];V=[(a,random.randint(0,9)) for a in v]
            e=min(sum(math.hypot(U[i][0]-V[p[i]][0],U[i][1]-V[p[i]][1]) for i in range(n)) for p in itertools.permutations(range(n)))/n
            r=float(stats.wasserstein_distance_nd(mk(U),mk(V))); b[2]+=abs(r-e)>1e-7*max(1,e)
    print(tag,'wrong W1/energy/W1-2D',b,'of',N)
ep=1_700_000_000_000_000_000
i64=lambda x:np.array(x,np.int64)
run('small ints',lambda:random.randint(-20,20),i64); run('epoch ns',lambda:ep+random.randint(0,300),i64); run('epoch lists',lambda:ep+random.randint(0,300),list); run('2^53',lambda:2**53+random.randint(-9,9),i64); run('uint64 top',lambda:2**64-1-random.randint(0,300),lambda x:np.array(x,np.uint64)); run('signed ends',lambda:random.choice([-2**63,2**63-1-0])+0,lambda x:np.array(x,np.int64),60,False)
run('uint8',lambda:random.randint(0,255),lambda x:np.array(x,np.uint8)); run('floats',lambda:random.randint(-100,100),lambda x:np.array(x,float)/8 if False else np.array(x,float))
print(stats.wasserstein_distance([0,1,3],[5,6,8]),stats.wasserstein_distance([0,1],[0,1],[3,1],[2,2]),stats.energy_distance([0,8],[0,8],[3,1],[2,2]),stats.wasserstein_distance([1.,np.inf],[1.,2]),stats.wasserstein_distance([True,False],[True,True]))
