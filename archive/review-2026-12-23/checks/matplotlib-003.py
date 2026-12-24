import random, numpy as np, matplotlib; matplotlib.use("agg")
import matplotlib.pyplot as plt
from fractions import Fraction as F
r=random.Random(3); print(matplotlib.__version__); fig,ax=plt.subplots(); bad={}; tot={}
for t in range(1500):
    n=r.randint(1,9); x=[r.randint(0,6) for _ in range(n)]; reg=r.choice(["no weights","ordinary","wide"]); comp=r.random()<.6; cz=r.random()<.5; ori=r.choice(["vertical","horizontal"])
    w=None if reg=="no weights" else [r.uniform(.1,3) for _ in range(n)] if reg=="ordinary" else [2.0**r.randint(-90,90) for _ in range(n)]
    l=ax.ecdf(x,w,complementary=comp,compress=cz,orientation=ori); X,Y=l.get_data() if ori=="vertical" else l.get_data()[::-1]; l.remove()
    W=[F(1)]*n if w is None else [F(v) for v in w]; T=sum(W); k=(reg,"complementary" if comp else "ordinary"); tot[k]=tot.get(k,0)+1
    # last (post-step) value at each distinct data coordinate is P(X<=v) or P(X>v)
    f=False
    for v in sorted(set(x)):
        i=max(j for j,a in enumerate(X) if a==v); e=sum(q for q,z in zip(W,x) if (z>v if comp else z<=v))/T
        # complementary curves use steps-pre: the level after v is the next ordinate
        want=F(float(Y[min(i+1,len(Y)-1) if comp else i]))
        f|=abs(want-e)>F(1,2**48)*(e if e else 1)
    bad[k]=bad.get(k,0)+f
for k in sorted(tot): print(k,"plots with a wrong probability",bad[k],"of",tot[k])
