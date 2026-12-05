# SCIPY-021 · Five binomial trials can have zero reported variance

For five independent trials, each with success probability `p = 1 - 2**-53`, SciPy reports a variance of zero for the number of successes. Counting failures in the same experiment gives a positive variance. The two counts add to five, so their variances must agree. A Bernoulli trial at the same probability also returns excess kurtosis below −2, which is impossible for a nonconstant random variable with finite fourth moment.

```python
import numpy as np
from scipy.stats import bernoulli, binom

p = np.nextafter(1.0, 0.0)
print(binom.var(5, p), binom.var(5, 1 - p))
print(bernoulli.stats(p, moments="sk"))
```

| Quantity | SciPy 1.18.1 and development | Reference |
| --- | ---: | ---: |
| Variance of the success count in five trials, `p = 1 - 2**-53` | 0 | 5.5511151231257817e−16 |
| Variance of the corresponding failure count | 5.5511151231257817e−16 | 5.5511151231257817e−16 |
| Count variance with `n=np.int8(5)`, `p=np.float16(0.99951171875)` | 0 | 0.0024402141571044922 |
| Bernoulli skewness, `p = 1 - 2**-53` | 0 | −94906265.624251544 |
| Bernoulli excess kurtosis, same probability | −9007199254740996 | 9007199254740987 |
| Bernoulli skewness and excess kurtosis, `p = 0.5` | 0, −2 | 0, −2 |

The reference enumerates every count using the exact rational probability represented by the input. It sums the central moments before taking the square root needed for skewness. Testing used the PyPI 1.18.1 wheel and a native build of SciPy development commit `6f9fede65849`, the default-branch tip on December 5, 2026 UTC. [Standalone example](reproduce.py) · [Release output](evidence/repro-release.txt) · [Development output](evidence/repro-head.txt) · [Environment and source](evidence/source-check.txt)

## Cause and proposed change

The binomial implementation computes the variance by subtracting separately rounded values of `n*p` and `n*p²`. At the example probability, those values round to the same number. The Bernoulli implementation asks the binomial helper only for its default mean and variance. The generic code then obtains standardized moments through differences of raw moments. Near one, cancellation destroys the quantities it needs. [Binomial and Bernoulli implementations](https://github.com/scipy/scipy/blob/6f9fede65849b39db0dc2526a640e44b2fa08e2c/scipy/stats/_discrete_distns.py#L105-L186) · [Generic moment calculation](https://github.com/scipy/scipy/blob/6f9fede65849b39db0dc2526a640e44b2fa08e2c/scipy/stats/_distn_infrastructure.py#L1203-L1252)

The draft promotes narrow inputs before multiplication and uses `v = n*p*(1-p)`. The skewness is `(1-2*p)/sqrt(v)` and the excess kurtosis is `(1-6*p*(1-p))/v`. Bernoulli obtains its variance and standardized moments from the one-trial binomial. Its raw moments use the identity Xⁿ = X for every positive integer order on the two-point support. At a point mass, the draft returns zero variance and NaN standardized moments. SciPy’s newer `Binomial` class already uses the factored variance. [Draft patch and regression tests](fix.patch) · [Newer SciPy implementation](https://github.com/scipy/scipy/blob/6f9fede65849b39db0dc2526a640e44b2fa08e2c/scipy/stats/_univariate_distribution/_distributions.py#L630-L643)

Seven of twelve new test cases failed on the development baseline. All twelve passed with the draft, and both discrete-distribution test modules passed (510 cases). All 211 supplementary comparisons matched the independent reference or control after the patch. Those include narrow inputs, frozen distributions, location shifts and Bernoulli raw moments down to the smallest positive binary64 value. [Test commands](evidence/commands.md) · [Baseline failures](evidence/test-head.txt) · [Patched tests](evidence/test-patched.txt) · [Supplementary checks](check_reference.py) · [Baseline comparisons](evidence/reference-head.txt) · [Patched comparisons](evidence/reference-patched.txt)

## Upstream history

Earlier reports describe endpoint behavior and spurious warnings. The 2014 fix by ev-br limited work to requested moments. The later migration by czgdp1807 replaced the Boost statistics calls with arithmetic that includes the subtraction above. A separate report describes float32 behavior on an Intel Mac under Docker. Searches of issues, pull requests, commits and release notes found this related work and no exact prior report of the two interior-probability examples. Checked December 5, 2026 UTC. [Issue #2400](https://github.com/scipy/scipy/issues/2400) · [Issue #3817](https://github.com/scipy/scipy/issues/3817) · [PR #3820](https://github.com/scipy/scipy/pull/3820) · [PR #20393](https://github.com/scipy/scipy/pull/20393) · [Issue #15961](https://github.com/scipy/scipy/issues/15961) · [Search log](evidence/upstream-check.txt) · [Registry review #85](https://github.com/1337isnot1337/scientific-correctness/issues/85)

## Independent review

Three separate AI agents using the same model reviewed scientific validity, patch behavior and prior art on December 5, 2026 UTC. A second agent independently differentiated the Bernoulli cumulant-generating function and used additivity for binomial trials. Six of twelve quantities disagreed on the release and on development. All twelve matched with the final patch. [Independent calculation](evidence/independent_reference.py) · [Release](evidence/independent-release.txt) · [Development](evidence/independent-head.txt) · [Patched](evidence/independent-patched.txt)

A separate patch reviewer found a custom invalid-value regression and an overflow warning in earlier drafts. It verified the revised patch against 64 exact Bernoulli raw moments and all 510 tests in the two affected test modules. [Patch review](evidence/binomial-review.md) · [Review code](evidence/binomial-review.py) · [Observed output](evidence/binomial-own.txt) · [Independent prior-art review](evidence/independent-prior-art.md)
