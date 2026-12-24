import random, math, sys, statistics
from fractions import Fraction as F
print(sys.version.split()[0]); r=random.Random(2)
P={"uniform":lambda t:F(1,2),"triangular":lambda t:1-abs(t),"parabolic":lambda t:F(3,4)*(1-t*t),"quartic":lambda t:F(15,16)*(1-t*t)**2,"triweight":lambda t:F(35,32)*(1-t*t)**3}
C={"uniform":lambda t:t/2+F(1,2),"triangular":lambda t:(t+1)**2/2 if t<=0 else 1-(1-t)**2/2,"parabolic":lambda t:F(1,2)+F(3,4)*(t-t**3/3),"quartic":lambda t:F(1,2)+F(15,16)*(t-2*t**3/3+t**5/5),"triweight":lambda t:F(1,2)+F(35,32)*(t-t**3+3*t**5/5-t**7/7)}
wrong={}; tot={}; ex={}; out=0
for t in range(6000):
    reg=r.choice(["ordinary","ties at bounds","fine spacing","nanoseconds","mixed ns"]); k=r.choice(list(P)); n=r.randint(1,6)
    if reg=="ordinary": h=r.uniform(.2,3); d=[r.uniform(-5,5) for _ in range(n)]; x=r.uniform(-6,6)
    elif reg=="ties at bounds": h=r.choice([1,2,.5]); d=[r.randint(-8,8)/2 for _ in range(n)]; x=r.randint(-8,8)/2
    elif reg=="fine spacing": u=math.ulp(1.0); h=r.choice([.75,1.25,2.5,3,1.5])*u; d=[1+r.randint(0,6)*u for _ in range(n)]; x=1+r.randint(0,6)*u
    else:
        e=1_770_000_000*10**9+r.randint(0,999); h=r.choice([2,3,5,2.5,100]); d=[e+r.randint(-6,6) for _ in range(n)]; x=e+r.randint(-6,6)
        if reg=="mixed ns": d[0]=float(d[0]); x=r.choice([x,float(x)])
    X,H,D=F(x),F(h),[F(v) for v in d]; T=[(X-v)/H for v in D]
    ep=sum(P[k](q) for q in T if abs(q)<=1)/(n*H); ec=sum(1 if q>=1 else 0 if q<=-1 else C[k](q) for q in T)/n
    a=statistics.kde(d,h,k)(x); b=statistics.kde(d,h,k,cumulative=True)(x); tot[reg]=tot.get(reg,0)+1
    bad=abs(F(a)-ep)*H>F(1,10**12) or abs(F(b)-ec)>F(1,10**12); wrong[reg]=wrong.get(reg,0)+bad; out+=not(0<=b<=1+1e-12) or a<0
    if bad: ex.setdefault(reg,(k,d,h,x,a,float(ep),b,float(ec)))
for q in sorted(tot): print(q,"wrong",wrong[q],"of",tot[q],ex.get(q,""))
print("probabilities outside [0,1] or negative densities:",out)
