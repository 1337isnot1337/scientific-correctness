## Independent patch review

Reviewed December 5, 2026 UTC on Linux x86-64 with CPython 3.14.10. Starting from NumPy commit `c8fa8d8b9a58d4286e5d6d8865da6011c46d45cf`, I independently extracted the affected files, applied the patch, and copied those files into a fresh installation of the native build at that commit. The patch's SHA-256 is `d9698fa6ef8fdded6577c9044284876ccf6662426f3eb9125ad8d600550d0913`.

With the regression tests alone, 2 failed and 2 passed. With the implementation and stubs applied, the complete polynomial suite passed all 632 tests. The compatibility check covered 66 complex cases and 23 real, object or invalid-input cases. These included NumPy scalars, homogeneous sequences, reversed arrays, infinities, NaNs in one component, and both signs of zero. Ordinary complex64 inputs retain the previous complex128 output. Integer and real inputs retained their previous result dtypes. The public interface continues to reject empty and two-dimensional arrays.

I independently tested two roots at `A=2**53` and `A+1`. The monic polynomial evaluated at `A-1` is exactly 2. With automatic domains, all six polynomial bases recovered that result. Complex rectangle bounds also retained finite nonzero components above binary64's maximum and below its smallest positive subnormal. This host has 52 explicit fraction bits in double and 63 in long double. I did not run a Windows or equal-precision long-double build. The checks condition each extended-precision property on the corresponding platform capability.

Run `python check.py` against the patched installation and `python -m pytest -q numpy/polynomial/tests` against the patched source.

The upstream reveal tests and five independent client assertions passed under mypy 2.4.0. Homogeneous ordinary and extended complex inputs infer the matching dtype. A sequence of possibly ordinary or extended complex NumPy scalars infers a union of the result dtypes. An unconstrained input annotated as `NDArray[np.complexfloating]` reveals `ndarray[Any, Any]` on both baseline and patch. The existing real overload advertises float64 for float16, float32 and long-double inputs even though the runtime preserves those dtypes. A direct strict check of the entire installed `polyutils.pyi` reported 31 overload-overlap diagnostics both before and after, with five from `getdomain` each time. In the patch one of these describes the extended overload and the broad object fallback. The public-client checks pass independently of these declaration diagnostics.

I recommend marking the patch reviewed on the tested NumPy backend. The existing linear-algebra restriction on extended-precision inputs to `Polynomial.fit` is outside this case.

[Runtime checks](compatibility.py) · [Runtime results](compatibility.txt) · [Client type assertions](types_client.pyi) · [Type-checker output](types_client.txt) · [Generic input annotation](inference.pyi)
