import random, numpy as np, sklearn, itertools, warnings
from sklearn.metrics import dcg_score, ndcg_score, label_ranking_average_precision_score as lrap
warnings.simplefilter('ignore'); random.seed(4); print(sklearn.__version__)
def dcg(g,s,k):
    n=len(g); tot=c=0
    for p in itertools.permutations(range(n)):
        if all(s[p[i]]>=s[p[i+1]] for i in range(n-1)): tot+=sum(g[p[i]]/np.log2(i+2) for i in range(min(k,n))); c+=1
    return tot/c
def L(y,s):
    r=[i for i in range(len(y)) if y[i]]
    return sum(sum(s[j]>=s[i] and y[j] for j in range(len(y)))/sum(s[j]>=s[i] for j in range(len(y))) for i in r)/len(r)
for dt in ('u1','i1','u2','i4','u4','i8','u8','f4','f8'):
    b=[0,0,0];N=250
    for _ in range(N):
        n=random.randint(2,5)
        if dt in('f4','f8'): pool=[random.randint(-4,4) for _ in range(3)]
        elif dt=='?': pool=[0,1]
        else: ii=np.iinfo(dt); pool=[ii.min,ii.max,ii.max-1,0,random.randint(ii.min,ii.max)]
        s=[random.choice(pool) for _ in range(n)]; g=[random.randint(0,4) for _ in range(n)]; k=random.randint(1,n); S=np.array([s],dt)
        if not any(g): g[0]=1
        e=dcg(g,s,k); b[0]+=abs(dcg_score([g],S,k=k)-e)>1e-9; b[1]+=abs(ndcg_score([g],S,k=k)-e/dcg(g,g,k))>1e-9
        y=[random.randint(0,1) for _ in range(n)]
        if 0<sum(y)<n: b[2]+=abs(lrap([y],S)-L(y,s))>1e-6
    print(dt,'wrong DCG/NDCG/LRAP',b,'of',N)
