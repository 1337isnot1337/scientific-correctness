# NUMPY-018 · Unsigned sample counts can reverse the apparent direction of a rotation

A signal that rotates clockwise by a quarter turn per sample has frequency −0.25 cycles per sample. Its four-point Fourier transform puts all of its power in bin 3. NumPy labels that bin +63.75 when the sample count is stored as `np.uint8(4)`. Changing only the length to the Python integer `4` gives the correct label. The spacing is 1 throughout this example. [NumPy frequency-bin definition](https://numpy.org/doc/stable/reference/generated/numpy.fft.fftfreq.html)

```python
import numpy as np

signal = [1, -1j, -1, 1j]
peak = abs(np.fft.fft(signal)).argmax()      # 3
print(np.fft.fftfreq(4)[peak])             # -0.25
print(np.fft.fftfreq(np.uint8(4))[peak])   # 63.75
```

| Sample count | NumPy 2.5.5 and development `c8fa8d8` at bin 3 | Expected | Proposed patch |
| --- | ---: | ---: | ---: |
| `int(4)` | −0.25 | −0.25 | −0.25 |
| `np.uint8(4)` | +63.75 | −0.25 | −0.25 |
| `np.uint16(4)` | +16383.75 | −0.25 | −0.25 |
| `np.uint32(4)` | +1073741823.75 | −0.25 | −0.25 |
| `np.uint64(4)` | `OverflowError` | −0.25 | −0.25 |

The four-point axis in standard order is `[0, 1, -2, -1] / 4`. The implementation negates `n // 2` in the unsigned input type before constructing the negative indices. With an eight-bit count the negation wraps to 254. On this input, the range constructor produces the indices 254 and 255, which become +63.5 and +63.75 after division by four. Converting the half-length to a Python integer before negating it yields the documented start of −2. NumPy’s signature explicitly accepts NumPy integer scalars. [Pinned implementation](https://github.com/numpy/numpy/blob/c8fa8d8b9a58d4286e5d6d8865da6011c46d45cf/numpy/fft/_helper.py#L168-L177) · [Type signature](https://github.com/numpy/numpy/blob/c8fa8d8b9a58d4286e5d6d8865da6011c46d45cf/numpy/fft/_helper.pyi#L47-L53)

## Independent review

All eight odd- and even-length regression cases failed on the clean development build. After independent patch application, all 278 NumPy FFT tests passed. A further 291 grids matched the signed modular reference within the reviewer's tolerance, covering the signed and unsigned scalar widths, odd and even lengths, and both signs of the sampling interval. Four unsigned scalar types correctly identified a known negative-frequency peak. Tests used the native CPU backend on Linux x86-64 and CPython 3.14.10. [Regression and proposed patch](fix.patch) · [Independent patch review](evidence/patch-review.md) · [Reference calculation](evidence/independent_reference.py) · [Build and test commands](evidence/commands.md)

## Upstream status

On December 5, 2026 UTC, the latest release and the current development branch both exhibited the error. Searches found no matching NumPy report or fix. The open output-dtype proposal retains the unsigned negation. The earlier “64bit-ints” report addressed Python 2 long inputs. Historical release checks found that the eight-bit case worked on 1.26.4 and failed on 2.0.0. The 64-bit case already raised an exception on 1.26.4. Current SciPy delegates this calculation to NumPy. [Prior-art review](evidence/prior-art.md) · [Search results](evidence/searches.json) · [Historical output](evidence/history.txt) · [Registry issue #91](https://github.com/1337isnot1337/scientific-correctness/issues/91)

[Run the example](reproduce.py) · [Release output](evidence/repro-release.txt) · [Development output](evidence/repro-head.txt) · [Patched output](evidence/repro-patched.txt) · [Build and patch hashes](evidence/source-check.txt)
