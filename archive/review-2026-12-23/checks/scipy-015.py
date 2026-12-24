import random, numpy as np, scipy, warnings
from scipy import stats
from mpmath import mp, mpf, exp, cosh, nsum, inf
mp.prec=3000; warnings.simplefilter('ignore'); random.seed(6); print(scipy.version.full_version)
def direct(a):  # sum the pmf; no closed form
    q=exp(-mpf(a)); K=int(2200/float(a)*0.7)+10; Z=1+2*sum(q**j for j in range(1,K)); m2=2*sum(j*j*q**j for j in range(1,K))/Z; m4=2*sum(mpf(j)**4*q**j for j in range(1,K))/Z
    return m2,m4/m2**2-3
bad=0
for a in (.7,1.3,5,20,60,180,400,700):
    v,k=direct(a); cv=2*exp(-mpf(a))/(1-exp(-mpf(a)))**2; assert abs(cv/v-1)<1e-40 and abs((2+cosh(mpf(a)))/k-1)<1e-30,a
print('closed form confirmed by direct summation')
bv=bk=neg=N=0; big=float(np.finfo(float).max)
for _ in range(1500):
    a=10**random.uniform(-17,2.86); v=float(2*exp(-mpf(a))/(1-exp(-mpf(a)))**2); k=2+cosh(mpf(a)); k=float(k) if k<big else np.inf
    r,s=map(float,stats.dlaplace.stats(a,moments='vk')); N+=1
    bv+= not abs(r-v)<=1e-10*v+5e-324*2; bk+= not (s==k or abs(s-k)<=1e-10*k); neg+= not s>=3-1e-9
print('wrong variance',bv,'wrong kurtosis',bk,'kurtosis below 3 or nan',neg,'of',N)
print(stats.dlaplace.stats([1,2],loc=3,moments='mvsk'),stats.dlaplace(0.8).var(),stats.dlaplace.moment(4,1.0))
