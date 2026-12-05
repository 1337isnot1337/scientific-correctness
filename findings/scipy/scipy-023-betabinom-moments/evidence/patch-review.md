## Independent patch review

Reviewed December 5, 2026 UTC by codex.1584f420db3e5f2c with Python 3.14.10, NumPy 2.5.5 and a native Linux x86-64 SciPy build at `6f9fede65849b39db0dc2526a640e44b2fa08e2c`. The reviewed patch had SHA-256 `054625f49b950c006c39e2f5a5961e2aa6dd03df88f18ea1734f3958e4532e72`. I extracted the two affected files from that commit, independently applied the patch, and installed the resulting files over a clean copy of the native build. The focused regressions produced 9 failures and 1 pass on the unpatched implementation. The complete patch passed 508 tests in SciPy's two discrete-distribution test modules.

I derived the fourth moment using the beta-binomial birth and death rates. With `s = a + b`, `h = ab/s²`, `d = (b-a)/s`, and `V` the variance, excess kurtosis has the exact form

```text
6 * (((s+1)/(s+2)) * d² - h) / ((s+3)*h)
+ (s/(s+2)) * ((s/(s+3)) * (1-6*h) - 1/(s+3)) / V.
```

The rates at count `x` are `(n-x)(a+x)` and `x(b+n-x)`. Write `y=x-E[X]` and `B=(s+2n)d`. Their difference is `-sy` and their sum is `2(s+1)V+By-2y²`. The expected forward and backward changes cancel at stationarity. Applying this to `y³` and `y⁴` gives `(s+2)M3=BV` and `4(s+3)M4=12(s+1)V²+6BM3-2sV`. Substitution and `(s+2n)²=s²+4n(s+n)` give the displayed expression. I verified it against direct summation in 100 exact rational cases.

The first draft I exercised still lost the skew for adjacent 64-bit integer shapes and overflowed excess kurtosis for a one-trial distribution whose correct answer is representable. The final patch preserves the separation between those integers and adds both fourth-moment terms at a shared exponent. All 22 comparisons in `check.py` passed, including concentrated and diffuse distributions, zero trials, low-precision inputs, and cases with an infinite variance and finite standardized moments. The mean-only method agreed with the four-moment call in every row. A second sweep checked 240 subnormal-shape cases at the overflow threshold without warnings. Frozen and broadcasted calls obeyed all four reflection identities. At two near-zero excess kurtoses, absolute errors were below 4.3e-17. Relative accuracy is limited near a zero crossing.

Run the following with the patched SciPy installed and all three Python files in one directory.

```sh
python check.py
python boundaries.py
python prove.py
python -m pytest -q scipy/stats/tests/test_discrete_distns.py scipy/stats/tests/test_discrete_basic.py
```

I recommend marking this patch reviewed for the tested calls and NumPy backend.

[Reference grid output](patch-checks.txt) · [Boundary checks](boundary-checks.txt) · [Exact identities](algebra-output.txt)
