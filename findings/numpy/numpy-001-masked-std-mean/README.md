# NumPy MaskedArray.std ignores the supplied mean

I verified the error on NumPy main commit
`f14ff1a5b61f361633abe7e708e28dd055837b70`. The affected entry points
are `numpy.std(a, mean=...)` when `a` is a `MaskedArray`, and
`a.std(mean=...)`. [Pinned source](https://github.com/numpy/numpy/blob/f14ff1a5b61f361633abe7e708e28dd055837b70/numpy/ma/core.py#L5613-L5634)

## Reproduce

Run [reproduce.py](reproduce.py) with the unpatched development build. The two valid
float32 readings are 100,000,000 and 100,000,008. A third reading
is masked. The readings are exactly representable as float32 and
their mean, 100,000,004, is exactly representable as float64.
The population standard deviation is exactly 4 because both
valid readings are four units from that mean.

| Calculation | Population standard deviation |
| --- | ---: |
| Exact arithmetic | 4 |
| `numpy.std(a.compressed(), mean=mean)` | 4 |
| `sqrt(a.var(mean=mean))` | 4 |
| Unpatched main, both entry points | 5.656854249492381 |
| Patched main, both entry points | 4 |

The documented `mean` keyword supplies a precomputed mean with
the reduced dimensions retained. The example uses a higher-precision
mean while keeping the original measurement array single-precision.
[Raw development output](../../../prior-art/scipy-numpy/numpy-latest-main.txt) · [numpy.std development documentation](https://numpy.org/devdocs/reference/generated/numpy.std.html) · [MaskedArray.std development documentation](https://numpy.org/devdocs/reference/generated/numpy.ma.MaskedArray.std.html)

## Root cause and fix

`MaskedArray.std` accepts `mean` but drops it when calling
`self.var`. That recomputes the center in float32 and rounds it
to the lower of the two observations. The two differences become
0 and 8, so the result is the square root of 32.

[fix.patch](fix.patch) forwards the supplied mean to the existing
variance implementation. It omits the keyword when the caller
omits it, preserving calls to subclass implementations of
`var` that accept the older signature. The regression covers
both a `MaskedArray` with an active mask and one without.

I built NumPy `2.7.0.dev0+git20261204.f14ff1a` from the pinned
checkout on Python 3.14.10. Both regression cases failed against
the original source and passed with the patch. The patched
`numpy/ma/tests` suite reported 4,445 passed and two expected
failures. [Unpatched output](evidence/main-before-output.txt) · [Failing tests](evidence/main-before-test.txt) · [Patched output](evidence/main-after-output.txt) · [Patched suite](evidence/main-after-test.txt)

## Upstream status

The original PR review discussed how a proposed `numpy.var`
wrapper could drop a supplied mean for subclasses. The PR recorded
masked-array support as added. The merged `MaskedArray.std` call
still drops the argument. I found no separate report or patch for
that call. [Prior art and search evidence](../../../prior-art/scipy-numpy/README.md#numpy-masked-standard-deviation)

The patch is a local draft. Nothing was submitted upstream.

[Review NUMPY-001](https://github.com/1337isnot1337/scientific-correctness/issues?q=is%3Aissue+NUMPY-001+in%3Atitle) · [Default-branch comparison](../../../prior-art/default-branches.md#numpy-001)
