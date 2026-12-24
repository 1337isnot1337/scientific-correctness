# Matplotlib maps wide, finite data ranges to the wrong colors

Reproduced on December 4, 2026 (America/Chicago) at Matplotlib main [8737c377dd8d](https://github.com/matplotlib/matplotlib/commit/8737c377dd8dd665a3ef08c5712cd1889a99b831). The official nightly `3.12.0.dev997+g8737c377d` has a byte-identical `colors.py`. The environment used Python 3.12.3 and NumPy `2.6.0.dev0+git20261129.61ae52f`. [Source verification](evidence/source-check.txt)

## Reproduction and reference

Run `python reproduce.py` with the pinned nightly. For data `[-1e308, -5e307, 0, 5e307, 1e308]`, the documented linear map takes those five evenly spaced values to `[0, 0.25, 0.5, 0.75, 1]`. `PowerNorm(gamma=2)` squares those coordinates. The script evaluates the affine formula in exact rational arithmetic using the stored floating-point values, then rounds to the input dtype. The inverse on those coordinates should reproduce the input values. [Normalize](https://matplotlib.org/stable/api/_as_gen/matplotlib.colors.Normalize.html) · [PowerNorm](https://matplotlib.org/stable/api/_as_gen/matplotlib.colors.PowerNorm.html)

| Float64 operation | Current main | Expected |
| --- | --- | --- |
| `Normalize` | `[0, 0, 0, 0, nan]` | `[0, 0.25, 0.5, 0.75, 1]` |
| `PowerNorm(2)` | `[0, 0, 0, 0, nan]` | `[0, 0.0625, 0.25, 0.5625, 1]` |
| Either inverse on the expected coordinates | `[nan, inf, inf, inf, inf]` | `[-1e308, -5e307, 0, 5e307, 1e308]` |

For float16 with limits ±60000 and float32 with limits about ±3e38, `Normalize` gives `[0, 0.25, 0.5, inf, inf]` and `PowerNorm(2)` gives `[0, 0, 0, nan, nan]`. A color mapper can thereby assign the same low color to distinct values or classify a finite endpoint as missing. [Current output](evidence/repro-head.txt) · [Patched output](evidence/repro-patched.txt)

## Cause and draft fix

The forward methods subtract the lower bound in the input array's dtype before dividing by the span. The subtraction, span, or cast of the span to the working dtype can overflow. The inverse also explicitly forms the span, even when every requested result is representable. [Current implementation](https://github.com/matplotlib/matplotlib/blob/8737c377dd8dd665a3ef08c5712cd1889a99b831/lib/matplotlib/colors.py)

The [draft patch](fix.patch) halves finite inputs and limits before computing differences when a limit exceeds half the maximum magnitude of the working dtype. The common factor cancels. The inverse uses `(1 - t)*vmin + t*vmax` when its direct span would overflow, with `t` equal to the normalized coordinate or its inverse power. The patch targets wide finite ranges and tests both directions. It leaves other extrapolation and colorbar arithmetic for separate evaluation.

Eleven new cases failed on the baseline and two controls passed. All 13 passed with the patch. The combined colors and colorbar suite recorded 418 passes and two skips. An additional script checked 135 coordinates against exact fractions across three dtypes and checked the public `Colorizer` RGBA output against three expected colors. Both test overlays use the same nightly and the source at the pinned SHA. [Baseline tests](evidence/test-head.txt) · [Patched tests](evidence/test-patched.txt) · [Colors and colorbar suite](evidence/test-colors-and-colorbar.txt) · [Reference script](check_reference.py) · [Reference results](evidence/reference-check.txt)

## Upstream status

The December 4 search covered open and closed issues, pull requests, current API and change notes, and recent history of `colors.py`. Issue #6825 identified analogous overflow with signed integer bounds and was addressed by using floating-point arithmetic. Issue #21167 concerns interpolation near the limits of a float32 image using `LogNorm`. Issue #12655 concerns tick and transform overflow. The search found no matching report or fix for the finite floating-point ranges in these two normalizers. [Search record](evidence/upstream-check.txt) · [Integer-bound report](https://github.com/matplotlib/matplotlib/issues/6825) · [Interpolation report](https://github.com/matplotlib/matplotlib/issues/21167) · [Tick report](https://github.com/matplotlib/matplotlib/issues/12655)

## Registry review

An independent review on December 23, 2026 confirmed the finding. [Review record](../../../archive/review-2026-12-23/README.md) · [Review #51](https://github.com/1337isnot1337/scientific-correctness/issues/51)
