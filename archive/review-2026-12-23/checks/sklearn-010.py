from fractions import Fraction as F
import random, numpy as np, sklearn, warnings, pickle, math
from sklearn.naive_bayes import GaussianNB
warnings.simplefilter('ignore'); random.seed(5); print(sklearn.__version__)
def pv(v,w=None):
    w=w or [1]*len(v); m=sum(a*b for a,b in zip(v,w))/F(sum(w)); return sum(b*(a-m)**2 for a,b in zip(v,w))/F(sum(w))
bad=pr=N=one=0
for t in range(400):
    B=random.randint(1,4); vs=random.choice([F(1,10),F(1,100)]); clf=GaussianNB(var_smoothing=float(vs)); data={0:[],1:[]}
    for b in range(B):
        n=random.randint(2,6); y=[0,1]+[random.randint(0,1) for _ in range(n)] if b==0 else [random.choice([0,1])]*n if random.random()<.5 else [random.randint(0,1) for _ in range(n)]
        s=random.choice([1,1,8,50]); x=[F(random.randint(-20,20)*s) for _ in y]
        for a,c in zip(x,y): data[c].append(a)
        clf.partial_fit(np.array([[float(a)] for a in x]),y,classes=[0,1]); eps=vs*pv(x)
        if random.random()<.3: clf=pickle.loads(pickle.dumps(clf))
    e=[float(pv(data[c])+eps) for c in (0,1)]
    if min(e)<=0: continue
    N+=1; r=clf.var_[:,0]; w=any(abs(a-b)>1e-8*max(1,b) for a,b in zip(r,e)); bad+=w; one+= w and B==1
print('predictive variance differs from class variance + last batch epsilon',bad,'(single batch',one,') of',N)
c=GaussianNB().fit([[0.],[1],[5],[6]],[0,0,1,1]); print(c.var_.tolist(),c.epsilon_)
