from sympy import Eq, S, __version__, exp
from sympy.stats import Bernoulli, Binomial, P, Skellam, density

print(f"SymPy {__version__}")
scaled = Binomial("X", 2, S.Half, succ=3, fail=1)
print(f"Binomial sum of scores 4, density {density(scaled)(4)}, expected {S.Half}")
bernoulli = Bernoulli("Y", S.Half, succ=7, fail=7)
binomial = Binomial("Z", 2, S.Half, succ=7, fail=7)
print(f"Bernoulli constant 7, probability {P(Eq(bernoulli, 7))}, expected 1")
print(f"Binomial constant 14, probability {P(Eq(binomial, 14))}, expected 1")
skellam = Skellam("W", 1, 0)
print(
    f"Skellam at 1 with rates 1 and 0, density {density(skellam)(1)}, expected {exp(-1)}"
)
