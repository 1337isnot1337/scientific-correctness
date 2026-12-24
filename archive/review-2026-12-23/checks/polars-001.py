# usage: python polars-001.py WVAR, where WVAR is the built example polars-001-wvar.rs
import random, subprocess, sys, math
from fractions import Fraction as F
import numpy as np
r=random.Random(1); L=[]; M=[]
def add(tag,dt,n,m,c,w,v): L.append("%s %d %d %d;%s;%s"%(dt,n,m,c,",".join(map(repr,w)),",".join(repr(float(x)) for x in v))); M.append((tag,dt,n,m,c,w,v))
for t in range(6000):
    dt=r.choice(["f8","f4"]); tp=np.float32 if dt=="f4" else np.float64; n=r.randint(1,7); k=r.randint(n,n+5); tag=r.choice(["ordinary","common offset","constant","negative offset"])
    o={"ordinary":0,"constant":r.choice([-5,3,293.15,1e6]),"common offset":10**r.uniform(1,5 if dt=="f4" else 9),"negative offset":-10**r.uniform(1,5 if dt=="f4" else 9)}[tag]
    v=[float(tp(o+(0 if tag=="constant" else r.gauss(0,1)))) for _ in range(k)]; w=[float(r.randint(0,4)) for _ in range(n)] if r.random()<.5 else [r.uniform(.1,3) for _ in range(n)]
    if sum(w)==0: w[0]=1.
    add(tag,dt,n,r.randint(1,n),r.random()<.3,w,v)
# the record's own regression cases
R0=len(L)
add("regression","f8",3,3,0,[1.,2.,1.],[2.0**30+i for i in range(5)]); add("regression","f4",3,3,0,[1.,2.,1.],[2.0**12+.25*i for i in range(5)]); add("regression","f8",2,2,0,[1.,2.],[-5.,-5.]); add("regression","f8",2,1,0,[3.,2.],[3.])
out=subprocess.run([sys.argv[1]],input="\n".join(L)+"\n",capture_output=True,text=True,check=True).stdout.split("\n")
B={}; T={}; NEG={}; W={}; C={}; CM={}
for (tag,dt,n,m,c,w,v),o in zip(M,out):
    o=o.split(",")
    if tag=="regression": print("regression",dt,w,o); continue
    for i,g in enumerate(o):
        off=(n-1)-(n-1)//2 if False else n//2
        if c: s=max(0,i-n//2); e=min(len(v),i+(n+1)//2); ws=max(0,n//2-(i-s)) 
        else: s=max(0,i-n+1); e=i+1; ws=n-(e-s)
        if g=="null": continue
        q=[F(x) for x in w[ws:ws+e-s]]; x=[F(a) for a in v[s:e]]; tw=sum(q)
        if tw==0: continue
        mu=sum(a*b for a,b in zip(q,x))/tw; ex=sum(a*(b-mu)**2 for a,b in zip(q,x))/tw; k=(dt,tag); T[k]=T.get(k,0)+1; g=float(g); NEG[k]=NEG.get(k,0)+(g<0)
        tol=(3e-5 if dt=="f4" else 1e-12)
        sp=float(max(abs(a-mu) for a in x))**2
        if not sp: C[k]=C.get(k,0)+(g!=0); CM[k]=max(CM.get(k,0),abs(g)/(float(max(map(abs,x)))*(2**-23 if dt=='f4' else 2**-52))**2 if g else 0); continue
        er=abs(g-float(ex))/sp if sp else 0; W[k]=max(W.get(k,0),er); B[k]=B.get(k,0)+(not er<=tol)
for k in sorted(T): print(k,"wrong",B.get(k,0),"negative",NEG[k],"of",T[k],"worst error relative to the squared spread %.2g"%W.get(k,0),"; windows of equal values not zero",C.get(k,0),"largest in units of (value*eps)**2 %.2g"%CM.get(k,0))
