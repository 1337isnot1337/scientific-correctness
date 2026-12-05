"""Kuiper false positive probabilities below the minimum attainable score.

For N points the Kuiper statistic V = D+ + D- is at least 1/N, because
D+ >= i/N - F(x_i) and D- >= F(x_i) - (i - 1)/N for the same i. A score D
below 1/N is therefore exceeded with probability one. kuiper_two uses the
one-sample probability with the effective size Ne = n1 n2 / (n1 + n2), so two
identical samples (D = 0) must also give a false positive probability of one.

The script also checks P(V >= D) against a Monte Carlo simulation of uniform
samples for D at and above 1/N, where the existing formulas apply.
"""

import numpy as np

import astropy
from astropy.stats import kuiper, kuiper_false_positive_probability, kuiper_two

print("astropy", astropy.__version__)
print()

print("kuiper_false_positive_probability(D, N); exact value 1 for D <= 1/N")
print(f"{'N':>4} {'D':>8} {'fpp':>32}")
for N in (1, 3, 5, 10, 20):
    for D in (0.0, 0.5 / N, 1.0 / N):
        fpp = kuiper_false_positive_probability(D, N)
        print(f"{N:>4} {D:>8.4f} {fpp!r:>32}")
print()

print("kuiper_two on identical or interleaved samples; each D is the smallest score the")
print("two sample sizes allow, so the exact false positive probability is 1")
cases = {
    "identical, 2 and 2": ([1.0, 2.0], [1.0, 2.0]),
    "identical, 6 and 6": (np.arange(6.0), np.arange(6.0)),
    "identical, 10 and 10": (np.arange(10.0), np.arange(10.0)),
    "identical, 20 and 20": (np.arange(20.0), np.arange(20.0)),
    "same values, 4 and 12": (np.arange(4.0), np.repeat(np.arange(4.0), 3)),
    "interleaved, 3 and 3": ([1.0, 3.0, 5.0], [2.0, 4.0, 6.0]),
}
print(f"{'samples':>24} {'D':>8} {'Ne':>6} {'fpp':>44}")
for name, (a, b) in cases.items():
    a, b = np.asarray(a), np.asarray(b)
    D, fpp = kuiper_two(a, b)
    ne = len(a) * len(b) / (len(a) + len(b))
    print(f"{name:>24} {D:>8.4f} {ne:>6.3g} {fpp!r:>44}")
print()

print("One-sample kuiper of a single point; V = 1 for every sample, so P(V >= 1) = 1")
print("  kuiper([0.3]) =", kuiper(np.array([0.3])))
print()

print("Control: Monte Carlo P(V >= D) for uniform samples (400,000 draws each)")
rng = np.random.default_rng(1)
print(f"{'N':>4} {'min V':>8} {'1/N':>8} {'D':>8} {'Monte Carlo':>12} {'fpp':>10}")
for N in (3, 5, 10):
    u = np.sort(rng.random((400_000, N)), axis=1)
    i = np.arange(1, N + 1)
    V = (i / N - u).max(axis=1) + (u - (i - 1) / N).max(axis=1)
    for D in (1.25 / N, 1.5 / N, 2.5 / N):
        print(f"{N:>4} {V.min():>8.5f} {1 / N:>8.5f} {D:>8.4f} {np.mean(V >= D):>12.4f}"
              f" {kuiper_false_positive_probability(D, N):>10.4f}")
