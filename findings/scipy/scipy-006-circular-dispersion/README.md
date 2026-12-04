# SciPy circular dispersion rounds tightly clustered directions to zero

Verified on SciPy main `40960087786198b6a7a35612ab3857e32d64598f` on
2026-12-04 UTC. The compiled runtime was
`2.0.0.dev0+git20261203.80a1a3e`. Its circular-statistics implementation
matched the current checkout byte for byte, and the current checkout
supplied the regression tests.
[Pinned variance source](https://github.com/scipy/scipy/blob/40960087786198b6a7a35612ab3857e32d64598f/scipy/stats/_circstats.py#L491-L503) · [Pinned standard deviation source](https://github.com/scipy/scipy/blob/40960087786198b6a7a35612ab3857e32d64598f/scipy/stats/_circstats.py#L615-L632)

## Reproduction

Run in this finding’s directory with the recorded unpatched package installed.

```sh
python reproduce.py
```

For the pair `[-delta, +delta]`, the sine components cancel and the
mean resultant length is `cos(delta)` near zero. The exact circular
variance is `2*sin(delta/2)**2`. The exact circular standard deviation
is `sqrt(-2*log1p(-variance))`. At `delta = 1e-200`, that expression
equals `delta` to binary64 precision, even though the variance itself
rounds to zero in binary64.
[SciPy circular variance definition](https://docs.scipy.org/doc/scipy/reference/generated/scipy.stats.circvar.html) · [SciPy circular standard deviation definition](https://docs.scipy.org/doc/scipy/reference/generated/scipy.stats.circstd.html) · [Baseline output](evidence/baseline-output.txt) · [Patched output](evidence/patched-output.txt)

| Case | Current main | Reference and patched |
| --- | ---: | ---: |
| Float32 circular variance at `delta ≈ 1e-5` | 0 | Approximately `5e-11` |
| Float32 circular standard deviation at `delta ≈ 1e-5` | 0 | Approximately `1e-5` |
| Float64 circular variance at `delta ≈ 1e-9` | 0 | Approximately `5e-19` |
| Float64 circular standard deviation at `delta ≈ 1e-9` | 0 | Approximately `1e-9` |
| Float64 circular standard deviation at `delta ≈ 1e-200` | 0 | Approximately `1e-200` |

## Cause and patch

For closely aligned observations, the mean resultant length `R` rounds
to one before `circvar` evaluates `1 - R` or `circstd` evaluates `log(R)`.
For unit vectors, the squared RMS distance from the mean vector equals
`1 - R²`. The patch obtains circular variance near one by evaluating
that squared distance and dividing by `1 + R`. It computes the RMS
distance with scaling to preserve a representable standard deviation
even when squaring it would underflow. The standard deviation uses
`log1p` with a limiting correction of one when the variance rounds to
zero. Small resultant lengths use their directly computed magnitude.

All six new NumPy regression cases failed before the change. The patched
circular-statistics test file finished with 187 passes, 88 skips and
10 expected failures in the CPU run. Extra checks covered rotated pairs,
near-antipodal pairs, and NaN omission. The five results in the table
matched the exact pair formulas.
[Patch](fix.patch) · [Baseline failures](evidence/baseline-tests.txt) · [Patched tests](evidence/patched-tests.txt) · [Numerical controls](evidence/controls.txt)

**Audit, December 4, 2026.** The regression identified each function with `func is stats.circvar`. Under SciPy's lazy Dask wrapper that comparison is false, so the test checked a variance against the standard-deviation formula and failed after the patch. The test now looks each function up by name. The implementation is unchanged. With `SCIPY_ARRAY_API=1` on the nightly build, 18 new cases failed before the change and the patched test file passed 268 tests, with 2 skips and 15 expected failures. [Audit record](../../../archive/audit-2026-12-04/README.md#scipy-006)

## Upstream status

PR #20766 improves angle scaling and rotation and handles the sign of
zero. Earlier issue #12740 concerns a resultant length slightly above
one. The issue, PR, review, release-note, and web searches yielded no
matching report for loss of dispersion when the resultant rounds to
one from below. All artifacts remain local.
[PR #20766](https://github.com/scipy/scipy/pull/20766) · [Issue #12740](https://github.com/scipy/scipy/issues/12740) · [Search results](evidence/prior-art.txt)

[Review SCIPY-006](https://github.com/1337isnot1337/scientific-correctness/issues/28) · [Default-branch comparison](../../../prior-art/default-branches.md#scipy-006)
