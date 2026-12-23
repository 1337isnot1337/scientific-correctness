import random, math, sys, statistics
from mpmath import mp, mpf, erf, sqrt, log, quad
mp.dps=50; print(sys.version.split()[0], statistics.__file__)
N=statistics.NormalDist; r=random.Random(1)
def cdf(x): return (1+erf(x/sqrt(2)))/2
def ref(m1,s1,m2,s2):
    m1,s1,m2,s2=map(mpf,(m1,s1,m2,s2))
    if s1==s2: return mp.erfc(abs(m1-m2)/(2*sqrt(2)*s1))
    if s1>s2: m1,s1,m2,s2=m2,s2,m1,s1
    mp.dps=80
    # crossings of the densities: (x-m1)^2/s1^2-(x-m2)^2/s2^2 = 2 log(s2/s1), 80 digits
    a=1/s1**2-1/s2**2; b=-2*(m1/s1**2-m2/s2**2); c=m1**2/s1**2-m2**2/s2**2-2*log(s2/s1); d=sqrt(b*b-4*a*c)
    lo,hi=sorted(((-b-d)/(2*a),(-b+d)/(2*a)))
    # narrow outside [lo,hi], wide inside
    H=lambda x: mp.erfc(x/sqrt(2))/2
    A=H(-(lo-m1)/s1)+H((hi-m1)/s1)
    u,v=(lo-m2)/s2,(hi-m2)/s2
    B=H(u)-H(v) if u>0 else H(-v)-H(-u)
    mp.dps=50; return A+B
# the reference itself checked against direct integration
def direct(m1,s1,m2,s2):
    f=lambda x: min(mp.npdf(x,m1,s1),mp.npdf(x,m2,s2)); lo=min(m1-12*s1,m2-12*s2); hi=max(m1+12*s1,m2+12*s2)
    return quad(f,mp.linspace(lo,hi,200),maxdegree=5)
mp.dps=20
print("reference vs direct integration",max(float(abs(ref(*q)-direct(*q))/ref(*q)) for q in[(0,1,1.5,1.25),(0,1,3,2),(2,.5,1,3)])); mp.dps=50
for reg in("ordinary","close widths","adjacent widths","offset","tiny ratio"):
    w=neg=0; worst=0; n=400; hi1=0
    for _ in range(n):
        m1=r.uniform(-5,5); s1=10**r.uniform(-1,1); m2=m1+r.uniform(-4,4)*s1
        if reg=="ordinary": s2=s1*r.uniform(1.2,5)
        elif reg=="close widths": s2=s1*(1+10**r.uniform(-14,-3))
        elif reg=="adjacent widths": s2=math.nextafter(s1,99)
        elif reg=="offset": o=2.0**r.randint(30,50); s1=r.choice([.5,1.,2.]); m1=o; m2=o+r.randint(-6,6)/2; s2=s1*r.choice([1.5,2,3])
        else: s2=s1*10**r.uniform(3,20)
        g=N(m1,s1).overlap(N(m2,s2)); e=ref(m1,s1,m2,s2); err=float(abs(mpf(g)-e)/e); w+=err>1e-9; worst=max(worst,err); neg+=not 0<=g<=1; hi1+=g!=N(m2,s2).overlap(N(m1,s1))
    print(reg,"relative error above 1e-9:",w,"of",n,"worst %.2g"%worst,"outside [0,1]:",neg,"asymmetric:",hi1)
print([N(0,1).overlap(N(m,math.nextafter(1.0,2.0))) for m in(1.5,12)],[float(ref(0,1,m,math.nextafter(1.0,2.0))) for m in(1.5,12)])
