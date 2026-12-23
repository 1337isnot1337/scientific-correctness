import random, numpy as np, scipy, warnings
from scipy import stats
from mpmath import mp, mpf, gammainc
mp.prec=1600; random.seed(4); warnings.simplefilter('ignore'); print(scipy.version.full_version)
def ref(x,y,l):
    l=mpf(l); S=mpf(0)
    for a,b in zip(x,y):
        a,b=mpf(a),mpf(b)
        S+= 2*a*mp.log(a/b) if l==0 else 2*b*mp.log(b/a) if l==-1 else 2*a*((a/b)**l-1)/(l*(l+1))
    return S
def draw():
    k=random.randint(2,6); y=[random.randint(5,60) for _ in range(k)]; x=list(y)
    for _ in range(random.randint(1,8)):
        i,j=random.sample(range(k),2)
        if x[i]>3: x[i]-=random.randint(1,3); x[j]+=0; x[j]=x[j]
    d=sum(y)-sum(x); x[random.randrange(k)]+=d
    return x,y
names=[('near 0',lambda:random.choice([-1,1])*10**random.uniform(-320,-1)),('near -1',lambda:-1+random.choice([-1,1])*10**random.uniform(-16,-1)),('interval edge',lambda:random.choice([.25,-.25,-.75,-1.25])+random.uniform(-1e-3,1e-3)),('ordinary',lambda:random.uniform(-3,3)),('named',lambda:random.choice([1,2/3,-.5,-2,0,-1]))]
for tag,g in names:
    bad=neg=sig=0;worst=0;N=600
    for _ in range(N):
        x,y=draw(); l=g(); r=stats.power_divergence(x,y,lambda_=l); e=ref(x,y,l); p=float(gammainc(mpf(len(x)-1)/2,e/2,regularized=True)) if e>0 else 1.
        s=float(r.statistic); er=abs(s-float(e))/max(float(e),1e-3); worst=max(worst,er if np.isfinite(er) else np.inf); bad+= not er<1e-8; neg+=not s>=-1e-12; sig+= (not np.isnan(r.pvalue)) and (r.pvalue<.05)!=(p<.05) and abs(p-.05)>1e-6
    print(tag,'wrong statistic',bad,'negative or nan',neg,'wrong 5% decision',sig,'of',N,'worst error %.2g'%worst)
print(stats.power_divergence([0,10,10],[5,8,7],lambda_=1e-9).statistic, float(2*sum(mpf(a)*mp.log(mpf(a)/b) for a,b in((10,8),(10,7)))), stats.power_divergence([0,10,10],[5,8,7],lambda_=-1+1e-9).statistic, stats.power_divergence([0,10,10],[5,8,7],lambda_=-1.).statistic)
print(stats.chi2_contingency([[10,20],[30,5]],lambda_=1e-13)[0],stats.chi2_contingency([[10,20],[30,5]],lambda_=0)[0])
