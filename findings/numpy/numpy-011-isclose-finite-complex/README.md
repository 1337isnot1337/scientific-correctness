# NumPy isclose accepts distant finite complex values

The default comparison reports `1.25e308 + 1.25e308j` and `1.4e308 + 1.4e308j` as close when passed as complex128 arrays. The distance is approximately `2.1213e307`, more than 10,700 times the documented tolerance of `1.9799e303`. The same comparison through `allclose` or `numpy.testing.assert_allclose` also accepts the pair. With Python complex scalars, `isclose` raises `OverflowError`. [NumPy isclose definition](https://numpy.org/devdocs/reference/generated/numpy.isclose.html) · [Registry review](https://github.com/1337isnot1337/scientific-correctness/issues/66)

## Reproduction and reference

In each operand the real and imaginary components agree, so its magnitude is the absolute value of either component multiplied by √2. The reproducer computes the distance and tolerance with 90-digit decimal arithmetic starting from the exact binary64 components and tolerances. Run `python reproduce.py` with the development build. [Reproducer](reproduce.py) · [Baseline output](evidence/baseline.txt) · [Patched output](evidence/patched.txt)

## Cause and draft patch

The implementation forms `abs(b)` before multiplying by `rtol`. In the example, the magnitude is about `1.9799e308`, above the binary64 maximum, even though every component and the final tolerance fit. The array check therefore compares the finite distance with an infinite threshold. Python's complex scalar magnitude raises when the norm overflows.

The draft detects an infinite magnitude from a finite complex reference and scales both operands and the absolute tolerance by one quarter for those comparisons. That leaves room to subtract components at opposite ends of the same floating-point format before taking the norm. The relative term uses the comparison distance's precision when a wider operand can produce distances outside the reference dtype's range. The regressions cover positive and negative cases for `complex64`, `complex128`, and `clongdouble`, Python complex scalars, mixed precisions, masked inputs, and nearby genuinely nonfinite values. [Draft patch](fix.patch)

## Development verification

NumPy `2.7.0.dev0+git20261204.c8fa8d8` was built natively from the main-branch tip checked on 2026-12-04, using CPython 3.14.10 on Linux x86-64. All six new regressions failed on the baseline. The core numeric, testing utility, and masked-array core suites ran with both runtimes. They had 6,077 passes before the fix with the new cases deselected and 6,083 passes with the fix and new cases included. Both runs had one skip and three expected failures. The patch changes Python code, so the isolated baseline and patched copies used the same compiled extensions. [Upstream revision](https://github.com/numpy/numpy/commit/c8fa8d8b9a58d4286e5d6d8865da6011c46d45cf) · [Commands](evidence/commands.md) · [Build pins](evidence/source.txt) · [Baseline regressions](evidence/baseline-tests.txt) · [Baseline suites](evidence/baseline-suite.txt) · [Patched suites](evidence/patched-tests.txt)

A local timing check on ordinary finite complex128 arrays of length 1,000 measured 17.8–17.9 µs per call on the baseline and 20.1–21.1 µs with the draft. That check ran each variant twice and took the best of three timings per run. Measurements for larger arrays varied between runs. The added detection work on the ordinary complex path is worth checking during patch review. [Timing check](evidence/timing.md)

## Prior reports and attempted fixes

On 2026-12-04 I searched NumPy issues and pull requests, including comments, for `isclose` and `allclose` with combinations of `overflow`, `complex`, and `inf`. I also checked release notes, current comparison source, and downstream results for Python, PyTorch, and JAX. NumPy #15959 discusses operands with infinite or NaN components and led to downstream PyTorch work. NumPy #23669 reports a warning in a comparison that returns the correct result. NumPy #5018 includes a historical `allclose` bug from signed-integer absolute value. NumPy #31927 proposes scaling for a different overflow in the sum of squares inside `linalg.norm`. I found no earlier report or fix for the finite-complex reference magnitude overflow in this comparison. [NumPy #15959](https://github.com/numpy/numpy/issues/15959) · [NumPy #23669](https://github.com/numpy/numpy/issues/23669) · [NumPy #5018](https://github.com/numpy/numpy/issues/5018) · [NumPy #31927](https://github.com/numpy/numpy/pull/31927) · [PyTorch #36456](https://github.com/pytorch/pytorch/pull/36456)
