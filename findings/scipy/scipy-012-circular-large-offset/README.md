# SciPy circular statistics lose phase with large offsets in non-radian units

Verified on development wheel 2.0.0.dev0+git20261201.9542bb9 with NumPy 2.5.5 and Python 3.12. The installed circular-statistics module, its public exports, and the axis/NaN wrapper match the files at current upstream head [80a1a3efe377](https://github.com/scipy/scipy/commit/80a1a3efe377e0f0e68d247353b0cb80f49e3c0f) byte for byte. Checked on December 3, 2026 (America/Chicago). [SciPy releases](https://github.com/scipy/scipy/releases) · [development source](https://github.com/scipy/scipy/blob/80a1a3efe377e0f0e68d247353b0cb80f49e3c0f/scipy/stats/_circstats.py)

## Reproduction and reference

Run `python reproduce.py` with the current development implementation. With an eight-unit period and observations at `low + 2` and `low + 4`, the two phases are a quarter turn apart. Their circular mean is `low + 3` and their mean resultant length is `sqrt(1/2)`. The circular variance is `1 - sqrt(1/2)` and the circular standard deviation in input units is `sqrt(-2 * log(sqrt(1/2))) * 4/pi`. The observations, bounds, and expected mean are exactly representable as float64. [Circular mean definition](https://docs.scipy.org/doc/scipy/reference/generated/scipy.stats.circmean.html) · [circular variance definition](https://docs.scipy.org/doc/scipy/reference/generated/scipy.stats.circvar.html) · [circular standard deviation definition](https://docs.scipy.org/doc/scipy/reference/generated/scipy.stats.circstd.html)

For `low = 2**52`:

| Statistic | Expected | Unpatched | Patched |
| --- | ---: | ---: | ---: |
| Mean minus low | 3 | 2 | 3 |
| Variance | 0.2928932188134524 | 0.2683111311261791 | 0.2928932188134524 |
| Standard deviation | 1.060041454077588 | 1.006423011261294 | 1.060041454077588 |

The effect is silent. The unpatched variance is about 8.4% too low. The zero-offset control is correct. The `float32` run at `low = 2**22` gives variance 0.3590031266, versus 0.2928932188. The patch agrees with the analytic reference to float32 precision.

## Cause and patch

The shared implementation scales each observation to radians before calling sine and cosine. Multiplication by the rounded factor `2*pi/(high-low)` at large absolute magnitudes can change the phase separation. The mean also subtracts the entire offset from the small principal angle before taking the remainder, losing more precision.

[fix.patch](fix.patch) reduces large phases modulo the period in the original units before scaling, including the phase of the lower bound used to place the mean. For a period of `2*pi`, it keeps the original phase for trigonometric reduction. That preserves the existing accuracy test for huge radian input, where reduction by the floating-point approximation to `2*pi` would introduce error.

On the development wheel, the new regression failed for all six combinations of three offsets and two array backends. With the patched Python module installed over an isolated copy of the same wheel, the circular-statistics suite had 181 passes, one skip, and 10 expected failures on NumPy and Array API Strict. No compiled SciPy rebuild or full-suite run was used.

## Upstream status

The expanded [prior-art review](../../../prior-art/thread-audit-2026-12-04/README.md#scipy-circular-statistics-lose-phase-in-non-radian-units) traced the non-radian phase error to the calculation added by PR #20766, which tested large values already in radians. The Von Mises RFC discusses the general risk of precision loss when normalizing large angles. The searches found no matching report or fix for the non-radian case. [Prior accuracy issue](https://github.com/scipy/scipy/issues/20240) · [numerical improvements](https://github.com/scipy/scipy/pull/20766) · [Von Mises RFC](https://github.com/scipy/scipy/issues/19798#issuecomment-2144182303)

Recorded evidence is in [repro-release.txt](evidence/repro-release.txt), [repro-dev.txt](evidence/repro-dev.txt), [repro-patched.txt](evidence/repro-patched.txt), [test-dev.txt](evidence/test-dev.txt), [test-patched.txt](evidence/test-patched.txt), and [upstream-check.txt](evidence/upstream-check.txt). The patch and evidence are local.

## Registry review

An independent review on December 23, 2026 confirmed the finding. [Review record](../../../archive/review-2026-12-23/README.md) · [Review #53](https://github.com/1337isnot1337/scientific-correctness/issues/53)
