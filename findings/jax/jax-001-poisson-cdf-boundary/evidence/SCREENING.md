# JAX statistics screening

Pinned upstream main `a7f09b89d4ca64c0b9a57836cde43e6294bead35`.
The current implementation of the binomial PMF returns about
0.162755 at one success in a million trials with float32
probability near `1e-6`. The direct formula gives about 0.367880.
The original PR review already identified cancellation in the
gamma-function difference for large trial counts and few
successes. This candidate was set aside.
[Exact prior review](https://github.com/jax-ml/jax/pull/16566#discussion_r1244193279) · [Compiled probe](binom-probe.txt)

The separate Poisson CDF boundary error passed the audit.
[Verified report](../README.md)

Poisson entropy at large finite means also passed the audit. The pinned
build returns infinity for the entropy at one float32 mean and zero for
a representable gradient at another. The report includes float64
reproduction, the regression tests, and the prior-art findings.
[Verified report](../../jax-002-poisson-entropy/README.md) · [Initial probe](entropy-probe.txt)
