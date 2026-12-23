from fractions import Fraction as F
import random, numpy as np, warnings
warnings.simplefilter('ignore'); random.seed(8); print(np.__version__)
def J(xs,lo,hi,b):
    h=(hi-lo)/b; c=[0]*b
    for x in xs: c[min(int((x-lo)//h),b-1)]+=1
    n=len(xs); return sum(k*k for k in c)/(n*n*h)-2*sum(k*(k-1) for k in c)/(n*(n-1)*h)
bad=N=0; ex=[]
for t in range(150):
    n=random.randint(3,30); xs=[F(random.randint(0,64),64) for _ in range(n)]
    lo,hi=random.choice([(F(0),F(2)),(F(-1),F(3)),(min(xs),max(xs)),(F(0),F(1)),(F(1,4),F(3,4))])
    k=[x for x in xs if lo<=x<=hi]
    if len(k)<2 or min(k)==max(k) or lo==hi: continue
    L=[J(k,lo,hi,b) for b in range(1,101)]; m=min(L)
    b=len(np.histogram_bin_edges([float(x) for x in xs],bins='stone',range=(float(lo),float(hi))))-1
    N+=1
    ok= b<=100 and L[b-1]==m
    bad+= not ok
    if not ok and len(ex)<3: ex.append((str(lo),str(hi),n,'returned',b,'best',L.index(m)+1))
print('returned grid is not a minimiser in',bad,'of',N,ex)
