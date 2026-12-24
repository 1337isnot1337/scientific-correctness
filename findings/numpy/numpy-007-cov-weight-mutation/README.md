# NumPy cov() changes frequency weights supplied by the caller

Verified with the complete Python implementation module from the remote main commit [f14ff1a5b61f](https://github.com/numpy/numpy/commit/f14ff1a5b61f361633abe7e708e28dd055837b70) installed over a copy of development wheel 2.6.0.dev0+git20261129.61ae52f. Tested on December 3, 2026 (America/Chicago), using Python 3.12. [NumPy releases](https://github.com/numpy/numpy/releases) · [current development implementation](https://github.com/numpy/numpy/blob/f14ff1a5b61f361633abe7e708e28dd055837b70/numpy/lib/_function_base_impl.py#L2881-L2928)

## Reproduction and reference

Run `python reproduce.py`. The data are `[0, 1, 3]`, with frequency weights and analytic weights both taking the values `[2., 1., 1.]`. With the documented default of one degree of freedom, the combined weights are `[4, 1, 1]` and the weighted mean is 2/3. The weighted sum of squared residuals is 22/3. The denominator is `sum(f*a) - sum(f*a*a) / sum(f*a) = 6 - 10/6 = 13/3`, giving an exact expected variance of 22/13. [NumPy covariance formula](https://numpy.org/doc/stable/reference/generated/numpy.cov.html)

| Array use | Call | Expected | Unpatched | Patched |
| --- | ---: | ---: | ---: | ---: |
| Separate weight arrays | 1 | 1.692307692307692 | 1.692307692307693 | 1.692307692307693 |
| Separate weight arrays | 2 | 1.692307692307692 | 1.024390243902439 | 1.692307692307693 |
| Same array for both arguments | 1 | 1.692307692307692 | 2.444444444444445 | 1.692307692307693 |
| Same array for both arguments | 2 | 1.692307692307692 | 2.484848484848485 | 1.692307692307693 |

With separate arrays, the first call silently overwrites the first frequency from 2 to 4. The second call overwrites it again to 8 and computes a different variance. With one array for both arguments, the overwrite also changes the analytic weights before normalization in the first call. The two input arrays are preserved with the patch.

## Cause and patch

`np.asarray(fweights, dtype=float)` can reuse a float64 array supplied by the caller. The alias is assigned to `w`, and `w *= aweights` writes the product into that array. Integral-valued floats pass the frequency validation, so this path is reachable through normal calls.

[fix.patch](fix.patch) stores the weighted product in a new array. The regression checks the exact expected variance over two repeated calls with independent and shared weight storage. Both new cases fail with the unpatched module. All 17 tests in `TestCov` pass with the one-line fix. Verification used the upstream Python module on a development wheel and covered the covariance tests.

## Upstream status

The expanded [prior-art review](../../../prior-art/thread-audit-2026-12-04/README.md#numpy-cov-mutates-caller-supplied-frequency-weights) traced both the alias and multiplication to the original weighted covariance PR, including the original reviewer’s no-copy suggestion. The review did not identify the subsequent effect on caller-supplied weights. The later memory optimization proposal excluded weighted calls. Public searches found no report or patch for the overwrite. [Original weighted covariance PR](https://github.com/numpy/numpy/pull/4960) · [memory optimization proposal](https://github.com/numpy/numpy/pull/33023)

Recorded evidence is in [repro-release.txt](evidence/repro-release.txt), [repro-nightly.txt](evidence/repro-nightly.txt), [repro-head.txt](evidence/repro-head.txt), [repro-patched.txt](evidence/repro-patched.txt), [test-head.txt](evidence/test-head.txt), [test-patched.txt](evidence/test-patched.txt), and [upstream-check.txt](evidence/upstream-check.txt). The reproduction logs report the wheel revision. The source hashes in the upstream check identify the unpatched current-main module executed in the head run. The patch and evidence are local.

## Registry review

An independent review on December 23, 2026 confirmed the finding. [Review record](../../../archive/review-2026-12-23/README.md) · [Review #52](https://github.com/1337isnot1337/scientific-correctness/issues/52)
