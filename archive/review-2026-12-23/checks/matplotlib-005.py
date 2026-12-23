import random, warnings, numpy as np, matplotlib
from fractions import Fraction as F
from matplotlib.colors import Normalize, PowerNorm
warnings.simplefilter("ignore"); print(matplotlib.__version__)
r=random.Random(5); wrong={}; tot={}
def add(k,b): tot[k]=tot.get(k,0)+1; wrong[k]=wrong.get(k,0)+bool(b)
for t in range(1500):
    dt=r.choice([np.float16,np.float32,np.float64]); fi=np.finfo(dt); M=float(fi.max)
    reg=r.choice(["ordinary","half range","full range"])
    S={"ordinary":100.,"half range":M*.45,"full range":M*.999}[reg]
    a,b=sorted(float(dt(r.uniform(-S,S))) for _ in range(2))
    if reg=="full range": a,b=float(dt(-r.uniform(.51,.999)*M)),float(dt(r.uniform(.51,.999)*M))
    if b-a<S/50: continue
    x=np.array([a,b]+[min(max(float(dt(a*(1-q)+b*q)),a),b) for q in(r.random() for _ in range(5))],dtype=dt)
    g=np.asarray(Normalize(a,b)(x)); eps=float(fi.eps)
    e=[float((F(float(v))-F(a))/(F(b)-F(a))) for v in x]
    for p,q in zip(g,e): add((dt.__name__,reg,"Normalize"),not abs(float(p)-q)<=8*eps)
    g=np.asarray(PowerNorm(2,a,b)(x))
    for p,q in zip(g,e): add((dt.__name__,reg,"PowerNorm(2)"),not abs(float(p)-q*q)<=16*eps)
    c=np.array([0,1]+[r.random() for _ in range(4)],dtype=dt)
    for nm,no,pw in(("Normalize",Normalize(a,b),1),("PowerNorm(2)",PowerNorm(2,a,b),2)):
        inv=np.asarray(no.inverse(c))
        for p,q in zip(inv,c):
            ex=a*(1-float(q)**(1/pw))+b*float(q)**(1/pw); add((dt.__name__,reg,nm+".inverse"),not abs(float(p)-ex)<=16*eps*max(abs(a),abs(b)))
for k in sorted(tot): print(k,"wrong",wrong[k],"of",tot[k])
