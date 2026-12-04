# SymPy audit on master

The checkout is pinned to upstream master
`0e90dfe08cfef4bd4d0f96f8ea9fb80435ca851f`.
[Current source at the audit pin](https://github.com/sympy/sympy/commit/0e90dfe08cfef4bd4d0f96f8ea9fb80435ca851f)

The first candidate was the covariance term for a product in
`sympy.stats.error_prop.variance_prop` with `include_covar=True`.
For `f(x, y) = x*y`, first-order uncertainty propagation gives
cross term `2*x*y*Cov(x, y)`. The source adds a covariance
contribution divided by both factors after scaling the variance
contributions. SymPy issue #31275 already reports that factor as
item V283. Issue #31294 item S1 records a second problem in the
same path, including a reproduction containing that incorrect
factor. This candidate is already reported.
[Prior report #31275](https://github.com/sympy/sympy/issues/31275) · [Related reproduction #31294](https://github.com/sympy/sympy/issues/31294#issuecomment-7115798783) · [Search log](prior-art.txt)

The linear programming candidate also matches a prior report.
The current development build returns `(0, [0])` for
`linprog([1], bounds=(-4, 2))`, whose minimum is `-4`.
Item I1 in #31286 documents the same retained nonnegativity constraint.
[Solver audit](https://github.com/sympy/sympy/issues/31286) · [Search log](linprog-prior-art.txt)

The overlapping SymPy candidates were set aside and the audit
moved to Xarray. [Xarray finding](../../findings/xarray/xarray-001-weighted-quantile-overflow/README.md)
[Product implementation](https://github.com/sympy/sympy/blob/0e90dfe08cfef4bd4d0f96f8ea9fb80435ca851f/sympy/stats/error_prop.py)
