"""Compare the fourth-cumulant factorization with exact factorial moments."""
from fractions import Fraction
from itertools import product
from math import prod


def fourth(n,a,b):
    s=a+b
    h=a*b/s**2
    d=(b-a)/s
    v=n*h*(s+n)/(s+1)
    return (6*((s+1)/(s+2)*d*d - h)/(s*h+3*h)
            + (s/(s+2))*((s/(s+3))*(1-6*h)-1/(s+3))/v)


def finite_support(n,a,b):
    from math import comb
    def rising(x,n):
        return prod(x+i for i in range(n))
    mass=[comb(n,k)*rising(a,k)*rising(b,n-k)/rising(a+b,n)
          for k in range(n+1)]
    mu=sum(k*w for k,w in enumerate(mass))
    v=sum((k-mu)**2*w for k,w in enumerate(mass))
    m4=sum((k-mu)**4*w for k,w in enumerate(mass))
    return m4/v**2-3


if __name__ == '__main__':
    values=[Fraction(1,32),Fraction(1,2),Fraction(1),Fraction(4,3),Fraction(100)]
    for n,a,b in product([1,2,7,21],values,values):
        assert fourth(n,a,b)==finite_support(n,a,b)
    print("100 exact rational equalities verified")
