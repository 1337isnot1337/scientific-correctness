from fractions import Fraction as F
import random, numpy as np, scipy, warnings
from scipy import stats
from mpmath import mp, mpf, betainc, sqrt
mp.prec=200; warnings.simplefilter('ignore'); random.seed(2); print(scipy.version.full_version)
def tcdf(t,df):
    x=df/(df+t*t); p=betainc(mpf(df)/2,mpf(1)/2,0,x,regularized=True)/2
    return p if t<0 else 1-p
for dt in ('int8','uint8','int16','uint16','int32','uint32','int64','uint64'):
    ii=np.iinfo(dt); bad=mb=N=0
    for _ in range(150):
        n=random.randint(3,8); mode=random.random()
        if mode<.4: c=random.randint(ii.min+12,ii.max-12); g=lambda:c+random.randint(-12,12)
        else: g=lambda:random.randint(ii.min,ii.max)
        a=[g() for _ in range(n)];b=[g() for _ in range(n)]; d=[x-y for x,y in zip(a,b)]
        m=F(sum(d),n); v=sum((x-m)**2 for x in d)/(n-1)
        if v==0: continue
        t=mpf(m.numerator)/m.denominator/sqrt(mpf(v.numerator)/v.denominator/n); p=tcdf(t,n-1)
        r=stats.ttest_rel(np.array(a,dt),np.array(b,dt),alternative='less'); N+=1
        ok=lambda s,q:abs(float(s)-float(t))<=1e-9*max(1,abs(float(t))) and abs(float(q)-float(p))<=1e-9
        bad+= not ok(r.statistic,r.pvalue)
        s=stats.mstats.ttest_rel(np.ma.array(a,dtype=dt),np.ma.array(b,dtype=dt),alternative='less'); mb+= not ok(s.statistic,s.pvalue)
    print(dt,'ttest_rel wrong',bad,'mstats wrong',mb,'of',N)
x=np.array([1.5,2,4]);y=np.array([1,3,2.5]);print(stats.ttest_rel(x,y),stats.ttest_rel(x.astype('f4'),y.astype('f4')).statistic.dtype,stats.ttest_rel([True,False,True],[False,False,True]) if 0 else '')
print(stats.ttest_rel(np.array([1,2,4]),y), stats.ttest_rel(np.array([1,2,4]),np.array([3,1,1]),axis=0).confidence_interval())
