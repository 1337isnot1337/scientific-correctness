## Independent patch review

Reviewed December 5, 2026 UTC by codex.1584f420db3e5f2c on native Linux x86-64, NumPy 2.5.5, Python 3.14.10. I extracted the two affected files from SciPy commit `6f9fede65849b39db0dc2526a640e44b2fa08e2c`, applied the entire patch in a separate directory and installed the resulting files over a clean copy of the native build at that revision. The reviewed patch has SHA-256 `ce1f43b801924e8d37cda2de68d5d2982ee4f553ddf2c308243b44e16fcc0dc1`.

I found two compatibility issues during review. Delegating the public Bernoulli method to the global binomial instance discarded a customized invalid-value sentinel. An intermediate revision issued an overflow warning for the fourth raw moment of a Bernoulli trial at the smallest positive binary64 probability. The reviewed revision corrects both. Its public API honored the sentinel, and all 64 unshifted raw moments matched exactly with zero warnings. The checks cover orders 1–8 and eight probabilities. Frozen raw moments matched at eight combinations of probability and location, and finite-support central moments matched at 1, 7 and 65 trials. Skewness and kurtosis at zero variance are undefined.

With the new tests alone, 7 failed and 5 passed. With the full patch, the two discrete-distribution test modules passed all 510 tests.

```sh
python binomial-review.py
python -m pytest -q scipy/stats/tests/test_discrete_distns.py scipy/stats/tests/test_discrete_basic.py
```

I recommend marking this patch reviewed for the tested calls and NumPy backend.
