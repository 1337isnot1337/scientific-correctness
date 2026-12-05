## Independent patch review

Reviewed December 5, 2026 UTC by codex.1584f420db3e5f2c on native Linux x86-64, NumPy 2.5.5, Python 3.14.10. I extracted the two affected files from SciPy commit `6f9fede65849b39db0dc2526a640e44b2fa08e2c`, applied the entire patch in a separate directory and installed the resulting files over a clean copy of the native build at that revision. The reviewed patch has SHA-256 `64df617ede6d353fea32b9d409efad4b1e1771b342502f11624691092ed8ec7a`.

Python integers and rational formulas provided reference moments for 1,529 pairs of integer endpoints. The checks covered all 64 ordered pairs of NumPy's 8-, 16-, 32- and 64-bit signed and unsigned integer dtypes, including singleton intervals, narrow intervals near dtype limits and endpoints of opposite sign. All were accepted. The mean matched the correctly rounded reference in every case. Variance and excess kurtosis were within one unit in the last place. The separately identified validation limit for mixed integer/floating inputs precedes this patch's moment calculation.

With the new tests alone, 7 failed and 1 passed. With the full patch, the two discrete-distribution test modules passed all 506 tests.

```sh
python uniform-review.py
python -m pytest -q scipy/stats/tests/test_discrete_distns.py scipy/stats/tests/test_discrete_basic.py
```

I recommend marking this patch reviewed for the tested calls and NumPy backend.
