import random, numpy as np, scipy, warnings
from scipy import stats
from mpmath import mp, mpf, cos, sin, pi, sqrt, log, atan2, floor
mp.prec=400; random.seed(3); print(scipy.version.full_version)
def ref(x,lo,hi):
    P=mpf(hi)-mpf(lo); a=[2*pi*mpf(v)/P for v in x]; C=sum(map(cos,a))/len(x); S=sum(map(sin,a))/len(x)
    R=sqrt(C*C+S*S); m=atan2(S,C)*P/(2*pi)-mpf(lo); m=m-floor(m/P)*P
    return float(m),float(1-R),float(sqrt(-2*log(R))*P/(2*pi)),R,float(P)
def run(tag,gen,N=400,tol=1e-9):
    bad=[0,0,0];w=0
    for _ in range(N):
        x,lo,hi=gen(); m,v,s,R,P=ref(x,lo,hi)
        if R<1e-3: continue
        mm=float(stats.circmean(np.array(x),high=hi,low=lo)-lo); vv=float(stats.circvar(np.array(x),high=hi,low=lo)); ss=float(stats.circstd(np.array(x),high=hi,low=lo))
        d=abs(mm-m); d=min(d,abs(P-d)); 
        eps_lo=np.spacing(abs(float(lo)))   # the mean itself is rounded to a float near lo
        bad[0]+= d>tol*P+2*eps_lo; bad[1]+= abs(vv-v)>tol; bad[2]+= abs(ss-s)>tol*P*10
    print(tag,'wrong mean/var/std',bad,'of',N)
def big(per,mag):
    def g():
        lo=float(random.choice([-1,1])*random.randint(1,2**mag)*random.choice([1,per])); n=random.randint(2,7)
        return [lo+random.randint(0,int(per)*4)/4 if mag<40 else lo+random.randint(0,int(per)) for _ in range(n)],lo,lo+per
    return g
for per in (8.,24.,360.): run(f'period {per} offset 2^30',big(per,30)); run(f'period {per} offset 2^50',big(per,50))
run('samples far from [0,360)',lambda:([float(random.randint(-2**50,2**50)) for _ in range(4)],0.,360.))
run('degrees ordinary',lambda:([random.uniform(-360,360) for _ in range(5)],0.,360.))
run('radians ordinary',lambda:([random.uniform(-10,10) for _ in range(5)],0.,2*np.pi)) 
def radbig():
    return [float(random.randint(1,2**45)) for _ in range(4)]
bad=0
for _ in range(300):   # library convention for radians: sin/cos of the raw number, true pi
    x=radbig(); C=sum(cos(mpf(v)) for v in x)/4; S=sum(sin(mpf(v)) for v in x)/4; bad+=abs(float(stats.circvar(np.array(x)))-float(1-sqrt(C*C+S*S)))>1e-9
print('radians huge wrong var',bad,'of 300')
print(stats.circmean(np.array([350.,10.]),high=360,low=0),stats.circmean(np.array([0.1,6.2])),stats.circmean(np.array([[1.,2],[np.nan,3]]),high=360,axis=1,nan_policy='omit'),stats.circmean(np.float32([350,10]),high=360).dtype)
