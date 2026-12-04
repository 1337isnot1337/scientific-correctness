# SymPy candidates with prior art

Checked on SymPy master [1f573c2aacc](https://github.com/sympy/sympy/commit/1f573c2aaccabf924b98a59ea0e67efe2a989ace) on December 4, 2026 (America/Chicago).

- `Binomial` with nondefault scores can return a zero point mass at an attainable score. For two independent trials with outcomes 3 and 1, one of each has probability 1/2 and gives total 4. `density(X)(4)` returned 0. Issue #31294 describes this as D5.
- `Bernoulli` and `Binomial` lose mass when both scores are equal. In the replay, events that must occur returned probabilities 1/2 and 1/4. Issue #31294 describes this as D13.
- `Skellam(1, 0)` returns NaN for the mass at 1. The distribution reduces to Poisson with mean 1, so the mass is `exp(-1)`. Issue #31294 describes this as D10.

[Standalone probability replay](reproduce_stats.py) · [Captured output](stats-output.txt) · [SymPy tracker items D5, D10 and D13](https://github.com/sympy/sympy/issues/31294#issuecomment-7115796908)

[Polygon distance screening](polygon-parallel-edge-distance/README.md) records a current wrong result, a tested local patch, and a replay showing that closed PR #14633 already gave the correct distances. [PR #14633](https://github.com/sympy/sympy/pull/14633)
