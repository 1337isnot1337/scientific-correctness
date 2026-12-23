# NUMPY-012 · The byte order of integer coordinates changes the slope returned by NumPy

On current NumPy main, `np.gradient` reports a slope of $2^{-56}$ for a straight line with slope 1 when its 64-bit integer coordinates are stored in the opposite byte order from the host. This affects signed and unsigned coordinates. The same four-point example gives the correct result on the latest stable release, NumPy 2.5.5. [Development source](https://github.com/numpy/numpy/blob/a595280102bbf157cd583a72df75d3ac9bfc7181/numpy/lib/_function_base_impl.py#L1260-L1276) · [Release output](evidence/stable-output.txt) · [Registry review #70](https://github.com/1337isnot1337/scientific-correctness/issues/70)

## Reproduction

The test ran on x86-64 Linux with CPython 3.14.10 and a wheel built from NumPy main at `a595280102bbf157cd583a72df75d3ac9bfc7181`. The dtype expression selects the opposite byte order on either little- or big-endian machines. The data values remain the integers 0, 1, 2, 3. [Coordinate-array API](https://numpy.org/doc/stable/reference/generated/numpy.gradient.html) · [NumPy byte-order guide](https://numpy.org/doc/stable/user/byteswapping.html)

```python
import numpy as np

x = np.array([0, 1, 2, 3], dtype=np.dtype("int64").newbyteorder("S"))
print(np.gradient([0., 1., 2., 3.], x))
```

| Coordinate array on tested host | Observed derivative at each of the four points | Exact derivative |
| --- | ---: | ---: |
| Native int64 or uint64 | 1 | 1 |
| Opposite-byte-order int64 or uint64 | 1.3877787807814457e−17 | 1 |

For $y=x$, each one-sided or centered difference quotient is exactly 1. All differences, coordinates and values in this example are exactly representable. The reproduction script constructs both signed and unsigned versions of the same array in both byte orders. [Reproducer](reproduce.py) · [Development output](evidence/baseline-output.txt)

## Cause and proposed fix

The 64-bit coordinate path views the array as native `uint64` before it takes differences. That operation reinterprets the octets. On the tested little-endian system the big-endian encoding of 1 is therefore read as $2^{56}$. A unit change in the data divided by that coordinate difference yields the observed $2^{-56}$. The draft limits the zero-copy view to native-order arrays. Other 64-bit coordinates take the existing numerical conversion path, which respects their declared byte order. [One-line implementation change and regression test](fix.patch)

Both new regression cases fail on unpatched main. With the draft, the full function-base test module reports 1,531 passed and 73 skipped. The skips cover unsupported weighted-quantile test combinations and an optional dtype package. Further controls check analytic linear and quadratic derivatives across 72 grids, including irregular and descending coordinates, large offsets, and signed and unsigned dtypes. They also check a difference spanning the full 64-bit range. Execution was on a little-endian host using arrays in both encodings. [Patched output](evidence/patched-output.txt) · [Baseline tests](evidence/baseline-tests.txt) · [Patched tests](evidence/patched-tests.txt) · [Controls](verify_controls.py) · [Control output](evidence/controls.txt) · [Replay commands](evidence/commands.md)

## Earlier work

The merged integer-spacing fix addresses a different observable error in the same routine. Saurav Singla reported that casting large integer timestamps to float64 before differencing could lose nanosecond intervals. PR #33174 fixed that by computing integer differences first. Its review discusses a zero-copy optimization, and the merged code uses a native unsigned view for all 64-bit coordinate arrays. The implementation immediately before that change returns the correct result for the small opposite-byte-order grid. [Original timestamp report #33173](https://github.com/numpy/numpy/issues/33173) · [Merged PR #33174](https://github.com/numpy/numpy/pull/33174) · [Parent implementation output](evidence/before-merge-output.txt)

**An earlier unmerged implementation already handles this example.** For the timestamp report, 2Zest proposed converting coordinates to native signed or unsigned integers before taking unsigned views. I ran that PR’s actual implementation module against the current NumPy wheel. It returned slope 1 for both encodings and passed the 72-grid controls. That PR closed unmerged. Its description and discussion do not identify the byte-order reproducer. [Alternative PR #33255](https://github.com/numpy/numpy/pull/33255) · [Earlier implementation](https://github.com/numpy/numpy/blob/81aafe066eb70830e31d3d26a5fc988e19eb601b/numpy/lib/_function_base_impl.py) · [Example output](evidence/related-output.txt) · [Control output](evidence/related-controls.txt)

The December 4, 2026 search covered NumPy issues, pull requests and comments, cross-repository searches, the implementation’s commit history, release notes and changelogs. Earlier work also corrected wrapping differences for unsigned integer arrays. I found no earlier report identifying this byte-order regression. The earlier working proposal is recorded as applicable prior art. [Unsigned-integer issue #15207](https://github.com/numpy/numpy/issues/15207) · [Integer-handling fix #15212](https://github.com/numpy/numpy/pull/15212) · [Search results and revision record](evidence/prior-art.json)

## Update, December 23, 2026

NumPy fixed this on December 18, before a final 2.6 release. PR #33749 by Sebastian Berg views 64-bit coordinates as unsigned integers in their own byte order and tests both encodings. In a separate check against exact slopes, 549 of 1,500 byte-swapped grids were wrong on NumPy 2.6.0rc1 and none on the December 19 development wheel (`46adbee`). The two tests in this record pass on that wheel without the draft. [Merged fix](https://github.com/numpy/numpy/pull/33749) · [Review record](../../../archive/review-2026-12-23/README.md#numpy-012)
