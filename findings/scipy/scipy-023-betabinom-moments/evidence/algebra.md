# Beta-binomial excess kurtosis

Let `X` be the count, `n > 0`, `s = a+b`, `p = a/s`, `q = b/s`, `h = pq`, `d = q-p`, and `Y = X-np`. Its variance is `V = n h (s+n)/(s+1)`. Define the rising and falling transition factors at count `x`.

```text
U(x) = (n-x)(a+x)
D(x) = x(b+n-x)
```

The probability mass satisfies `P(X=x) U(x) = P(X=x+1) D(x+1)`; the endpoint factors vanish. It follows by shifting the summation index that the expectation of `U(X)[f(Y+1)-f(Y)] + D(X)[f(Y-1)-f(Y)]` is zero. Write `B = (s+2n)d`. Direct expansion gives

```text
U(X) - D(X) = -s Y
U(X) + D(X) = 2(s+1)V + B Y - 2 Y².
```

Taking `f(Y) = Y³` and `f(Y) = Y⁴`, and writing `M_j = E[Yʲ]`, gives

```text
(s+2) M₃   = B V
4(s+3) M₄ = 12(s+1)V² + 6 B M₃ - 2s V.
```

Thus the skewness is `B / ((s+2) sqrt(V))`. Substituting `M₃` into the fourth moment, subtracting three from `M₄/V²`, and using `(s+2n)² = s² + 4n(s+n)` gives the following exact expression.

```text
6 ((s+1)/(s+2) d² − h) / ((s+3) h)
+ [s/(s+2)] [s/(s+3) (1−6h) − 1/(s+3)] / V
```

The first term is the excess kurtosis of the beta distribution. The second accounts for the finite number of trials. When either term alone would exceed the floating-point range, the implementation adds them at a common binary exponent. Independent finite-support summation verified this identity exactly for 100 combinations of parameters. [Verification script](prove.py) · [Result](algebra-output.txt)
