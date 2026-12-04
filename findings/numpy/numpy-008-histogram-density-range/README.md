# NumPy histogram density can change when axes are permuted or weights are rescaled

`numpy.histogramdd(..., density=True)` can return infinity, zero, or one for the same unit-volume bin, depending on the order of its axes. `histogram` and `histogram2d` can also return zero or infinity for a finite density after all observation weights are multiplied by a common factor. [Review NUMPY-008](https://github.com/1337isnot1337/scientific-correctness/issues/61)

## Reproduction and reference

Run `python reproduce.py` with the pinned development build. A bin's density is its fraction of the in-range weight divided by the bin volume. The examples put all the weight in one bin, so the density is the reciprocal of that volume. The script multiplies the widths and takes the reciprocal with exact rational arithmetic. [NumPy density definition](https://numpy.org/doc/stable/reference/generated/numpy.histogramdd.html) · [Reproducer](reproduce.py) · [Baseline output](evidence/baseline.txt) · [Patched output](evidence/patched.txt)

| API and input | Baseline density | Reference density |
| --- | ---: | ---: |
| `histogramdd`, width exponents `(-700, -700, 700, 700)` | `inf` | 1 |
| `histogramdd`, width exponents `(700, 700, -700, -700)` | 0 | 1 |
| `histogramdd`, width exponents `(-700, 700, -700, 700)` | 1 | 1 |
| `histogram`, width `2**600`, weight `2**-800` | 0 | `2**-600` |
| `histogram`, width `2**-600`, weight `2**800` | `inf` | `2**600` |
| `histogram2d`, widths `2**500` and `2**-100`, weight `2**-800` | 0 | `2**-400` |

## Cause and draft patch

Both implementations divide the accumulated bin weights by each axis width, then by the total. Dividing by the first two widths of `2**-700` produces a temporary `2**1400`. That quotient overflows even though the other two widths would bring the density back to one. Applying the large widths first instead underflows to zero.

The draft shares density normalization between the public APIs. It uses the existing division sequence for ordinary inputs. If division signals overflow or underflow, the real-numeric path divides the binary significands and subtracts the exponents separately, then reconstructs the density with `ldexp`. A caller's floating-point error settings still apply to the reconstructed result. The scope is normalization after the bin widths, accumulated counts, and total have been computed. [Draft patch and regressions](fix.patch)

## Development verification

Tested on NumPy `2.7.0.dev0+git20261204.a595280`, the tip of `main` checked on 2026-12-04. The baseline histogram implementation matched that revision byte for byte. The isolated baseline and patched installations used the same native CPU build and differed in the Python normalization code for the patched run. [Upstream revision](https://github.com/numpy/numpy/commit/a595280102bbf157cd583a72df75d3ac9bfc7181) · [Commands](evidence/commands.md)

All five new regressions failed on the baseline and passed with the draft. The histogram and two-dimensional test modules reported 133 existing passes and one skip on the baseline, then 138 passes and one skip with the patch. Additional checks matched 112 exact-reference bin densities, preserved float64 and extended precision output on the tested build, and confirmed that the caller can request an exception for a genuinely out-of-range density. [Baseline regressions](evidence/baseline-tests.txt) · [Baseline modules](evidence/baseline-suite.txt) · [Patched modules](evidence/patched-tests.txt) · [Controls](verify_controls.py) · [Control output](evidence/controls.txt)

## Prior work

The December 4 search covered issues, pull requests, release notes, and external reports for `histogramdd` with `underflow`, `overflow density`, `permutation`, and `frexp`, plus `histogram density weights underflow`. NumPy issue #33499 and open PR #33517 concern overflow while constructing equal-width edges. NUMPY-005 documents signed integer wraparound while subtracting adjacent edges. The examples here supply floating-point edges whose widths, bin weights, and total are already representable. The search found no matching report or fix for the subsequent division sequence. [NumPy search](https://github.com/numpy/numpy/issues?q=histogramdd+overflow+density) · [Edge generation issue](https://github.com/numpy/numpy/issues/33499) · [Edge generation PR](https://github.com/numpy/numpy/pull/33517) · [Signed bin widths](../numpy-005-signed-bin-width/README.md)
