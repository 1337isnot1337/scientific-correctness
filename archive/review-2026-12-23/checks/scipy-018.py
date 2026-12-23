from fractions import Fraction as F
import random, numpy as np, scipy, warnings
from scipy import stats
from statistics import median
warnings.simplefilter('ignore'); random.seed(9); print(scipy.version.full_version)
def ts(x,y):
    s=[F(y[j]-y[i],1)/F(x[j]-x[i]) if False else (F(y[j])-F(y[i]))/(F(x[j])-F(x[i])) for i in range(len(x)) for j in range(len(x)) if x[j]>x[i]]
    return median(s)
def sg(x,y):
    return median([median([(F(y[j])-F(y[i]))/(F(x[j])-F(x[i])) for j in range(len(x)) if x[j]!=x[i]]) for i in range(len(x))])
def run(tag,gx,gy,dx,dy,N=300,masked=False):
    b=[0,0,0,0]
    for _ in range(N):
        n=random.randint(3,9); x=[gx() for _ in range(n)]
        if len(set(x))<n: x=sorted(set(x))
        n=len(x)
        if n<3: continue
        y=[gy() for _ in range(n)]; X=np.array(x,dx);Y=np.array(y,dy); e1,e2=float(ts(x,y)),float(sg(x,y)); ok=lambda r,e:abs(float(r)-e)<=1e-9*max(1e-300,abs(e)) or (e==0 and abs(float(r))<1e-12)
        b[0]+=not ok(stats.theilslopes(Y,X).slope,e1); b[1]+=not ok(stats.siegelslopes(Y,X).slope,e2)
        b[2]+=not ok(stats.mstats.theilslopes(np.ma.array(Y),np.ma.array(X)).slope,e1); b[3]+=not ok(stats.mstats.siegelslopes(np.ma.array(Y),np.ma.array(X)).slope,e2)
    print(tag,'wrong theil/siegel/mstats theil/mstats siegel',b,'of',N)
q=lambda:random.randint(-50,50)/8
ep=1_700_000_000_000_000_000
run('small ints',lambda:random.randint(0,40),lambda:random.randint(-40,40),'i8','i8'); run('epoch x, float y',lambda:ep+random.randint(0,300),q,'i8','f8'); run('epoch x, int y',lambda:ep+random.randint(0,300),lambda:random.randint(-40,40),'i8','i8')
run('epoch y',lambda:random.randint(0,40),lambda:ep+random.randint(0,300),'i8','i8'); run('uint64 top x',lambda:2**64-1-random.randint(0,300),q,'u8','f8'); run('int64 extremes',lambda:random.randint(-2**63,2**63-1),lambda:random.randint(-2**63,2**63-1),'i8','i8'); run('uint8 y',lambda:random.randint(0,40),lambda:random.randint(0,255),'i8','u1'); run('floats',q,q,'f8','f8'); run('float32',q,q,'f4','f4')
x=ep+np.array([0,1,2,3,4]); y=np.array([1.,np.nan,3,4,5]); print(stats.theilslopes(y,x,nan_policy='omit').slope,stats.siegelslopes(y,x,nan_policy='omit').slope,stats.theilslopes(y,x).slope)
print(stats.theilslopes([1,3,2,5]),stats.siegelslopes([1,3,2,5]),stats.theilslopes(np.arange(12.).reshape(3,4)**2,axis=1).slope)
