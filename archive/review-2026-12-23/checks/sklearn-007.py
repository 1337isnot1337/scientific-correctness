from fractions import Fraction as F
import random, numpy as np, sklearn, warnings
from sklearn.metrics import median_absolute_error, d2_absolute_error_score, mean_pinball_loss, d2_pinball_score
from sklearn.utils.stats import _weighted_percentile, _weighted_percentile_1d_sorted
warnings.simplefilter('ignore'); random.seed(2); print(sklearn.__version__)
def q(x,w,p):   # averaged inverted CDF on exact weights
    t=sorted((a,b) for a,b in zip(x,w) if b>0); W=sum(b for _,b in t); T=p*W; c=F(0)
    if p==0: return t[0][0]
    for i,(a,b) in enumerate(t):
        c+=b
        if c==T: return (a+t[i+1][0])/2 if i+1<len(t) else a
        if c>T: return a
for tag,sc in (('unit',lambda:0),('scale 2^-54',lambda:-54),('scale 2^-200..200',lambda:random.randint(-200,200))):
    m=d=s1=s2=N=0
    for _ in range(1200):
        n=random.randint(2,7); e=[random.randint(0,20) for _ in range(n)]; w=[random.randint(1,6) for _ in range(n)]; k=sc(); W=np.array([v*2.**k for v in w]); X=np.array(e,float)
        md=float(q([F(v) for v in e],[F(v) for v in w],F(1,2))); N+=1
        m+= median_absolute_error(np.zeros(n),X,sample_weight=W)!=md
        if len(set(e))>1:
            L=lambda c:sum(F(v)*abs(F(t)-c) for v,t in zip(w,e)); ex=float(1-L(F(0))/L(F(md))); d+=abs(d2_absolute_error_score(X,np.zeros(n),sample_weight=W)-ex)>1e-9
        p=random.randint(0,100); E=float(q([F(v) for v in e],[F(v) for v in w],F(p,100))); s1+= float(_weighted_percentile(X,W,p,average=True))!=E
        o=np.argsort(X,kind='stable'); s2+= float(_weighted_percentile_1d_sorted(X[o],W[o],np.array([float(p)]))[0])!=E
    print(tag,'wrong median error',m,'wrong D2',d,'wrong percentile',s1,'sorted routine',s2,'of',N)
print(median_absolute_error([0,1,5],[0,0,0]),median_absolute_error([0,1,5.],[0,0,0],sample_weight=[1,1,0]),_weighted_percentile(np.array([[1,2.],[3,np.nan],[5,6]]),np.ones(3),[25,50],average=True).tolist())
