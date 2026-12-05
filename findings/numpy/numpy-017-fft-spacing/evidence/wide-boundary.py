"""Check the overflow threshold in the platform's long-double format."""
from fractions import Fraction
import numpy as np

if __name__ == "__main__":
    info=np.finfo(np.longdouble)
    bits=int(info.nmant)
    emax=int(info.maxexp)
    emin=int(info.minexp)
    unit=emin-bits
    # The largest finite value has an all-ones significand of length bits+1.
    maxmant=(1 << (bits+1))-1
    max_units=Fraction(maxmant) * Fraction(2)**(emax-bits-1+unit)
    # At the tie between maximum finite and the next power of two, round up.
    overflow_units=Fraction((1 << (bits+2))-1) * Fraction(2)**(emax-bits-2+unit)
    checked=0
    fail=[]
    with np.errstate(over="ignore",under="ignore"):
        for n in (27,66,69,77,113,203,230,255,271,300,317,401,443):
            for k in range(1,n//2+1):
                u=round(Fraction(k,n)/max_units)
                for i in (u-1,u,u+1):
                    d = np.ldexp(np.longdouble(i),unit)
                    finite = Fraction(k,n) < i*overflow_units
                    actual=np.fft.rfftfreq(n,d)[k]
                    if bool(np.isfinite(actual)) != finite:
                        fail.append((n,k,i,finite))
                    checked+=1
    print(checked,"native long-double classification checks;",len(fail),"mismatches")
    print("Fraction bits:",bits,"unit exponent:",unit)
    for row in fail[:4]:
        print(row)
    raise SystemExit(bool(fail))
