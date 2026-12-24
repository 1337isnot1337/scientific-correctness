import random, warnings, itertools, numpy as np, astropy
from math import factorial
from astropy.stats import kuiper_false_positive_probability as fpp, kuiper_two, kuiper
warnings.simplefilter("ignore"); print(astropy.__version__)
r=random.Random(3); bad=0; tot=0
for t in range(3000):
    N=r.choice([r.randint(1,60),r.uniform(1,60)]); D=r.uniform(0,1)/N if r.random()<.9 else 1/N
    p=fpp(D,N); tot+=1; bad+= isinstance(p,complex) or not p==1
print("D<=1/N not equal to one:",bad,"of",tot)
# monotone and continuous across 1/N, agreement with an exact simulation above it
j=0
for N in range(1,40):
    p=fpp(np.nextafter(1/N,2),N); j+= not abs(p-1)<1e-9
print("jump just above 1/N for N in 1..39:",j)
rng=np.random.default_rng(0); w=0
for N in(2,3,5,8,13):
    uo=np.sort(rng.random((400000,N)),1); i=np.arange(1,N+1); V=(i/N-uo).max(1)+(uo-(i-1)/N).max(1)
    for D in(1.05/N,1.3/N,1.7/N,2.3/N):
        e=(V>=D).mean(); p=float(fpp(D,N)); b=abs(p-e)>5*np.sqrt(max(e*(1-e),1e-9)/4e5)+1e-6; w+=b; b and print("   ",N,round(D*N,2),"reported",p,"simulated",e)
print("disagreements with simulation above 1/N:",w,"of 20")
# exact two-sample null by enumerating all orderings
def V2(a,b): 
    s=sorted([(x,0) for x in a]+[(x,1) for x in b]); d=[0]; 
    for x,k in s: d.append(d[-1]+(1/len(a) if k==0 else -1/len(b)))
    return max(d)-min(d)
ex=[]
for n in(2,3,4):
    allv=[V2(c,[x for x in range(2*n) if x not in c]) for c in itertools.combinations(range(2*n),n)]
    a=list(range(0,2*n,2)); b=list(range(1,2*n,2)); D,p=kuiper_two(np.array(a,float),np.array(b,float))
    ex.append((n,round(D,4),p,sum(v>=D-1e-12 for v in allv)/len(allv)))
print("interleaved (n, D, reported, exact):",ex)
print("identical samples:",[(n,kuiper_two(np.arange(float(n)),np.arange(float(n)))[1]) for n in(1,2,3,6,10,20)])
