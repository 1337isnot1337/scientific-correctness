# NUMPY-017 · Positive sample spacing can give a negative real FFT frequency

A sequence that repeats every four samples with 25 seconds between samples has a 100-second period. Its frequency is +0.01 Hz. NumPy puts the peak in the correct Fourier bin, then labels it −0.03571428571428571 Hz when the spacing is stored as an eight-bit NumPy integer. The value 25 fits exactly in that type. [NumPy real-frequency definition](https://numpy.org/doc/stable/reference/generated/numpy.fft.rfftfreq.html)

```python
import numpy as np

signal = [1, 0, -1, 0] * 2
peak = abs(np.fft.rfft(signal)).argmax()        # 2
print(np.fft.rfftfreq(8, 25)[peak])            # 0.01
print(np.fft.rfftfreq(8, np.int8(25))[peak])   # -0.03571428571428571
```

| Spacing and observed bin | NumPy 2.5.5 | Development `c8fa8d8` | Exact frequency or its nearest binary64 value |
| --- | ---: | ---: | ---: |
| `np.int8(25)`, bin 2 | −0.03571428571428571 | −0.03571428571428571 | 0.01 |
| Python `25`, bin 2 | 0.01 | 0.01 | 0.01 |
| `np.float16(10000)`, bin 1 | 0 | 0 | 0.0000125 |
| Python `2.0**1022`, bin 1 | 0 | 0 | 2.781342323134e−309 |

The documented frequency of bin `k` is its signed cycle count divided by the record duration `n*d`. Both helpers evaluate the duration and then take its reciprocal. For eight-bit integers, `8*25` wraps from 200 to −56, so bin 2 becomes −1/28 Hz. A floating-point duration can overflow to infinity even when its reciprocal and the final frequencies are representable. [Pinned two-sided implementation](https://github.com/numpy/numpy/blob/c8fa8d8b9a58d4286e5d6d8865da6011c46d45cf/numpy/fft/_helper.py#L168-L177) · [One-sided implementation](https://github.com/numpy/numpy/blob/c8fa8d8b9a58d4286e5d6d8865da6011c46d45cf/numpy/fft/_helper.py#L230-L235) · [Reproducer](reproduce.py) · [Release output](evidence/repro-release.txt) · [Development output](evidence/repro-head.txt)

## Upstream status

The examples reproduced on the latest PyPI release and current development revision on December 5, 2026 UTC. Ameyanagi had already reported and fixed the large-floating-spacing case in shuhafft in September. The narrow-integer result changed between NumPy 1.26.4 and 2.0.0. Searches of NumPy and SciPy issues, pull requests, release notes and development source found no matching NumPy report or applicable fix. The open NumPy output-dtype proposal retains `n*d` on the original operands. [Earlier shuhafft report](https://github.com/Ameyanagi/shuhafft/issues/8) · [Merged shuhafft fix](https://github.com/Ameyanagi/shuhafft/pull/9) · [Prior-art review](evidence/prior-art.md) · [Search results](evidence/searches.json) · [Historical versions](evidence/history.txt) · [Registry issue #90](https://github.com/1337isnot1337/scientific-correctness/issues/90)

The same 100-second signal receives the wrong label through `scipy.fft.rfftfreq`, which uses NumPy on this backend. SciPy’s packed-real FFT stores the two-cycle peak at index 3. Its `fftpack.rfftfreq` calculates its own labels and also reports −0.03571428571428571 Hz. Both behaviors reproduced on SciPy 1.18.1 and current development revision `79534f6`. The development run used the matching Python helpers and an earlier development build for the native SciPy extensions. [SciPy reproduction](evidence/scipy_downstream.py) · [Release output](evidence/scipy-release.txt) · [Development output and source hashes](evidence/scipy-head.txt) · [Packed-real frequency convention](https://docs.scipy.org/doc/scipy/reference/generated/scipy.fftpack.rfftfreq.html)

## Independent review

The proposed change promotes narrow scalar spacings before multiplication. It uses the existing multiplication by a reciprocal for ordinary sampling intervals. For extreme intervals it changes the order of operations, with a separate check for rounding near the largest finite frequency. That check was needed because simply computing `(k/n)/d` sometimes turns a correctly rounded finite result into infinity. Arrays with one or more dimensions and unit-bearing objects retain their previous arithmetic. [Proposed patch and regression tests](fix.patch) · [Reviewer's boundary example](evidence/patch-review.md) · [Patched example output](evidence/repro-patched.txt)

Independent runs on Linux x86-64 and CPython 3.14.10 compared the frequency labels with exact rational calculations. Four new tests failed on the clean development build and one control passed. All 275 FFT tests passed after the change. The reviewer checked 224 grids, 8,256 binary64 results at the overflow boundary and 4,143 extended-precision classifications. All signs and finite/infinite classifications matched the reference. The largest finite binary64 error in the boundary sweep was one unit in the last place. Native extended-precision testing used the x87 format. The test's skip path was also exercised for a simulated binary64 `longdouble`. [Boundary checks](evidence/edge-final.txt) · [Extended-precision checks](evidence/wide-final.txt) · [Unit-aware and broadcast checks](evidence/patch-review.md) · [Build and test commands](evidence/commands.md)

The extra calculations cost more at subnormal spacings. In a paired local benchmark with 65,536 samples, the ordinary real-frequency grid took 27.32 µs on the baseline and 27.95 µs with the patch. A subnormal spacing took 29.19 µs and 423.00 µs respectively. The timings measure frequency-label generation only. For two simultaneous invalid arguments, `fftfreq(-1, 0.0)` now raises a negative-dimension `ValueError` before reaching division by zero. [Benchmark](evidence/benchmark.py) · [Paired timing results](evidence/timing-comparison.txt)

Applying this patch and the separate unsigned-length patch together passed all 283 FFT tests. With just the spacing patch, SciPy's NumPy-backed helper reported +0.01 Hz on the 100-second signal. SciPy's independently implemented packed-real helper still reported −0.03571428571428571 Hz. [Combined patch replay](evidence/pair-check.txt) · [SciPy outputs with patched NumPy](evidence/scipy-patched.txt) · [Unsigned-length report](../numpy-018-fft-unsigned-length/README.md)
