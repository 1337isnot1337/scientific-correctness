import random, numpy as np, sklearn, warnings
from sklearn.metrics import davies_bouldin_score as db
from mpmath import mp, mpf, sqrt
mp.prec=400; warnings.simplefilter('ignore'); random.seed(6); print(sklearn.__version__)
def ref(X,l):
    P=[[mpf(float(v)) for v in r] for r in X]; ks=sorted(set(l)); C=[];S=[]
    d=lambda a,b:sqrt(sum((x-y)**2 for x,y in zip(a,b)))
    for k in ks:
        m=[P[i] for i in range(len(P)) if l[i]==k]; c=[sum(z)/len(m) for z in zip(*m)]; C.append(c); S.append(sum(d(v,c) for v in m)/len(m))
    out=0
    for i in range(len(ks)):
        o=[(S[i]+S[j])/d(C[i],C[j]) for j in range(len(ks)) if j!=i]; out+=max(o)
    return float(out/len(ks))
for tag,sc in (('unit',lambda:1.),('1e-9',lambda:1e-9),('1e-6..1e-12',lambda:10**random.uniform(-12,-6)),('1e+-170',lambda:10.**random.choice([-170,170])),('1e4..1e9',lambda:10**random.uniform(4,9))):
    b=z=N=0;w=0
    for _ in range(400):
        k=random.randint(2,3); l=list(range(k))+[random.randrange(k) for _ in range(random.randint(k,6))]
        X=np.array([[random.uniform(-3,3)+4*c for _ in range(random.choice([2]))] for c in l])*sc()
        if len(set(l))>=len(l): continue
        e=ref(X,l); r=db(X,l); N+=1; b+=not abs(r/e-1)<1e-9; z+= r==0; w=max(w,abs(r/e-1))
    print(tag,'wrong',b,'returned zero',z,'of',N,'worst %.1e'%w)
print(db([[0,0],[0,0],[1,1],[1,1.]],[0,0,1,1]),db([[0,0],[2,2],[1,1],[1,1.]],[0,0,1,1]),db(np.float32([[0,1],[2,2],[5,1],[7,1]]),[0,0,1,1]))
