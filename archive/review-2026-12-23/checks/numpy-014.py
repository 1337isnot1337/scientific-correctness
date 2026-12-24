import random, warnings, numpy as np
from fractions import Fraction as F
warnings.simplefilter("ignore"); print(np.__version__)
r=random.Random(14); wrong={}; tot={}; ex={}
def ref(q,X,Y,p):
    p=abs(p); ph=sorted((x%p,i) for i,x in enumerate(X)); q=q%p; k=[a for a,_ in ph]; v=[Y[i] for _,i in ph]
    if q in k: return v[k.index(q)]
    k=[k[-1]-p]+k+[k[0]+p]; v=[v[-1]]+v+[v[0]]
    for i in range(len(k)-1):
        if k[i]<q<k[i+1]: return v[i]+(q-k[i])*(v[i+1]-v[i])/(k[i+1]-k[i])
for t in range(4000):
    reg=r.choice(["ordinary float","epoch query","epoch knots","large period","small ints"])
    n=r.randint(1,5); P=r.choice([4.,2.5,360.,7.,1e9,86400e9]) 
    off=r.choice([10**18,1_770_000_000*10**9,-10**18])
    if reg=="ordinary float":
        P=r.choice([4.,2.5,360.]); X=[r.uniform(0,P) for _ in range(n)]; Q=[r.uniform(-3*P,3*P) for _ in range(4)]
    elif reg=="small ints": X=r.sample(range(-20,20),n); Q=[r.randint(-50,50) for _ in range(4)]; P=r.choice([4,2.5,360,7])
    elif reg=="epoch query": X=[r.randrange(0,int(P*8))/8 for _ in range(n)] ; Q=[off+r.randint(0,int(P)) for _ in range(4)]
    elif reg=="epoch knots": X=[off+r.randint(0,int(P)) for _ in range(n)]; Q=[off+r.randint(0,int(P)) for _ in range(4)]
    else: P=r.choice([365*86400*10**9,2*10**18]); b=r.randint(2**54,P-100); X=[b+r.randint(0,40) for _ in range(n)]; Q=[b+r.randint(0,40) for _ in range(4)]
    p=F(P)
    if len({F(x)%p for x in X})<n: continue
    Y=[float(r.randint(-9,9)) for _ in range(n)]
    qa=np.array(Q,dtype=np.int64 if isinstance(Q[0],int) else float); xa=np.array(X,dtype=np.int64 if isinstance(X[0],int) else float)
    g=np.interp(qa,xa,Y,period=P)
    for a,q in zip(g,Q):
        e=ref(F(q),[F(x) for x in X],[F(y) for y in Y],p); tot[reg]=tot.get(reg,0)+1
        tol=F(1,2**36) if reg in("ordinary float",) else F(1,2**40)
        b=abs(F(float(a))-e)>tol*20; wrong[reg]=wrong.get(reg,0)+b
        if b: ex.setdefault(reg,(q,X,Y,P,float(a),float(e)))
for k in sorted(tot): print(k,"wrong",wrong[k],"of",tot[k],ex.get(k,""))
# the last knot of a cycle of 2**53+1 ticks
P=2**53+1; print("last knot:",np.interp(np.array([2**53]),np.array([0,2**53]),[1.,9.],period=P),"expected 9")
