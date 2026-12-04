# NumPy complex sign loses direction at the limits of the floating-point range

For a positive finite component `x`, the complex sign of `x + x*j` is `(1 + 1j) / sqrt(2)`. On the NumPy development tip it returns `1j` when `x` is the largest finite component and `1+1j` when `x` is the smallest positive subnormal. This occurs for `complex64`, `complex128`, and `clongdouble`. [NumPy sign definition](https://numpy.org/devdocs/reference/generated/numpy.sign.html) · [Registry review](https://github.com/1337isnot1337/scientific-correctness/issues/64)

## Reproduction and reference

Run `python reproduce.py` with the development build. For these inputs the exact magnitude is `sqrt(2) * x`, so dividing both components by it gives the same direction and unit magnitude for every positive finite `x` in the example. The reproducer fills the real and imaginary fields separately to preserve the component dtype. [Reproducer](reproduce.py) · [Baseline output](evidence/baseline.txt) · [Patched output](evidence/patched.txt)

| Component in each field | Baseline sign | Correct sign |
| --- | --- | --- |
| Largest finite positive value | `1j` | `(1+1j)/sqrt(2)` |
| Smallest positive subnormal value | `1+1j` | `(1+1j)/sqrt(2)` |

## Cause and draft patch

The C loop computes `hypot(real, imag)` in the original dtype before dividing. At the large input the magnitude overflows and the implementation takes its infinite-input branch. At the small input, the true magnitude rounds back to the original subnormal component, so the two quotients both become one.

The patch divides both finite components by their largest absolute component when the original scale can overflow the norm or place it in the subnormal range. A positive scaling factor preserves the phase, and the scaled magnitude is between one and `sqrt(2)`. Each of the three complex loops uses the limits of its corresponding component dtype. The regressions test all four quadrants at both extremes. [Draft patch](fix.patch)

## Development verification

Tested at NumPy `2.7.0.dev0+git20261204.a595280`, from the `main` commit checked on 2026-12-04. The patched C loop was built natively with the pinned submodules on Linux x86-64 using CPython 3.14.10. The baseline was a separate CPU development build at the same revision. [Upstream revision](https://github.com/numpy/numpy/commit/a595280102bbf157cd583a72df75d3ac9bfc7181) · [Build and test commands](evidence/commands.md) · [Source pins and native binary hashes](evidence/source.txt)

All six new regressions failed on the baseline and passed after rebuilding. The baseline ufunc and function-base suites had 4,840 passes and 60 skips with the new regressions deselected. The same suites with the patch and all six regressions had 4,846 passes and 60 skips. Those suites cover existing real and complex sign behavior and the `geomspace` consumer. Another 168 checks passed for unit magnitude across three precisions, four orientations, multiple powers-of-two scales, and calls with `out=` under strict floating-point error settings. [Baseline regressions](evidence/baseline-tests.txt) · [Baseline suites](evidence/baseline-suite.txt) · [Patched suites](evidence/patched-tests.txt) · [Controls](verify_controls.py) · [Control output](evidence/controls.txt)

## Prior reports and attempted fixes

NumPy PR #25441 defined complex sign as `z / abs(z)` for NumPy 2.0. The release notes and downstream Numba issue record the adoption of the Array API definition. Searches on 2026-12-04 covered NumPy issues, pull requests, code-review comments, and downstream reports for `complex sign` with `overflow`, `hypot`, `subnormal`, and `1e308`. I found no earlier report or fix for the finite-component magnitude failures reproduced here. [API change](https://github.com/numpy/numpy/pull/25441) · [Release notes](https://numpy.org/doc/2.0/release/2.0.0-notes.html#change-in-how-complex-sign-is-calculated) · [Array API sign definition](https://data-apis.org/array-api/latest/API_specification/generated/array_api.sign.html) · [Numba issue #9376](https://github.com/numba/numba/issues/9376)
