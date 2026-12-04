# PyTorch returns zero or negative Weibull variance at large concentration

For a Weibull distribution with unit scale and concentration `1e16`, PyTorch returns a negative float64 variance. The exact variance is positive and about `1.645e-32`, comfortably within the normal float64 range. At concentration `1e5`, the float32 calculation returns zero.

Tested December 4, 2026 with the CPU nightly `2.17.0.dev20261204+cpu` at `c9373e99f288b233249f4566a1ae130558d01a4e`. The Weibull module and eight directly relevant distribution modules matched upstream main `a4859b0e099298fe1720e9130f2cefb6e6155215` byte for byte. The regression tests were run from that upstream revision. [Pinned source](https://github.com/pytorch/pytorch/blob/a4859b0e099298fe1720e9130f2cefb6e6155215/torch/distributions/weibull.py#L84-L90) · [Source verification](evidence/source-verification.txt)

## Reproduction and reference

Run `python reproduce.py` with PyTorch and mpmath. The inputs are scalar tensors and the calculation uses the public `Weibull.variance` property.

| Dtype | Concentration | Nightly | Reference | Patched |
| --- | ---: | ---: | ---: | ---: |
| float32 | 1e5 | 0 | 1.64489103725e-10 | 1.64489075138e-10 |
| float64 | 1e8 | 0 | 1.64493402382e-16 | 1.64493402382e-16 |
| float64 | 1e16 | −1.11022302463e-16 | 1.64493406685e-32 | 1.64493406685e-32 |

Writing scale as $s$ and concentration as $k$, the variance is $s^2[\Gamma(1+2/k)-\Gamma(1+1/k)^2]$. The example evaluates this expression at 90 decimal digits. A second calculation uses $X=sE^{1/k}$ for an exponential random variable $E$ with mean 1. Integrating the first two moments of $k\,\mathrm{expm1}(\log(E)/k)$ avoids subtracting nearly equal raw Weibull moments. The two references agree at both concentrations checked by quadrature. [R distribution reference](https://stat.ethz.ch/R-manual/R-devel/library/stats/html/Weibull.html) · [Reproducer](reproduce.py) · [Original output](evidence/baseline-output.txt) · [Patched output](evidence/patched-output.txt)

## Cause and proposed correction

The two unit-scale moments approach 1 while their difference shrinks like $\pi^2/(6k^2)$. Rounding their gamma arguments, evaluating the moments, then subtracting them can wipe out the whole variance. Independently squaring the scale can also overflow. In particular, when $s=k$ grows large the variance approaches $\pi^2/6$ even when $s^2$ exceeds the largest representable number.

The draft factors out $(s/k)^2$ for concentrated distributions. It evaluates the remaining smooth function with a [4/4] Padé approximant derived from eight Taylor orders beyond its constant term. The verification script regenerates the coefficients from the gamma formula. The ordinary branch uses the original moment difference. The switch occurs at $k=32$ for float64 and $k=8$ for the other floating dtypes. [Patch and regression tests](fix.patch) · [Coefficient derivation, quadrature and gradient controls](verify-numerics.py)

## Patch verification

The regressions cover unit scale, large matching scale and concentration, the exponential special case, and the concentration derivative at each formula switch. Three of the four new CPU cases failed on the original implementation. The full patched distribution test module passed 248 tests and two subtests, with two skips. Ruff 0.14.4 passed its format and lint checks for both changed files. [Unpatched regression output](evidence/baseline-tests.txt) · [Patched module output](evidence/patched-tests.txt)

A separate control grid compared values and both parameter derivatives at 91 concentrations in each of float32 and float64, including the nearest representable values on either side of the switches. The largest relative error across the three outputs was $1.86\times10^{-6}$ for float32 and $8.62\times10^{-14}$ for float64. Twelve additional value checks covered float16 and bfloat16. Verification here covers CPU. [Control output](evidence/controls.txt)

## Prior art

The numerical mechanism has published precedent. On October 12, 2026, the Go statistics project explicitly documented cancellation of the Weibull gamma moments in SciPy at large shape and implemented a series for log-gamma differences. This PyTorch report credits that earlier work. [Prior implementation and explanation](https://github.com/go-statistics/stats/blob/911419785b7676ca2eb631362415dfadb0da10fe/weibull.go#L114-L157)

The PyTorch search covered issues, PRs, discussions on the original Weibull implementation, file history, published release entries, and public downstream reports. The 2018 implementation already uses this moment difference. Issue #198186 covers the mode at small concentration. Issues #203245 and #203520 discuss intermediate overflow and other distributions’ variances. I found no earlier PyTorch report or patch for the large-concentration Weibull variance in those sources. [Original implementation](https://github.com/pytorch/pytorch/commit/bca10ad70601f02674c4985e0f5d6541ac7239fd) · [Weibull mode issue](https://github.com/pytorch/pytorch/issues/198186) · [Other variance failures](https://github.com/pytorch/pytorch/issues/203245) · [Umbrella issue](https://github.com/pytorch/pytorch/issues/203520) · [Tracker queries](evidence/prior-art-queries.json) · [Registry review #38](https://github.com/1337isnot1337/scientific-correctness/issues/38)
