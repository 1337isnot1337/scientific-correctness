# POLARS-001 · Weighted rolling variance cancels under a common offset

`rolling_var` and `rolling_std` with `weights` compute the weighted variance as E[x²] − E[x]². When the values in a window share a large offset relative to their spread, the two terms cancel. The result can be zero, many times too large, or negative, and a negative variance turns `rolling_std` into NaN. Float32 room temperatures in kelvin, recorded to 0.01 K, are enough to trigger it. Even two identical integers give a negative variance and a NaN standard deviation. The unweighted rolling variance of the same data stays accurate.

## Reproduction

The affected kernel was reproduced on Polars development `main` at `bb50785ef016b8eddbf5c637c9ee31761558aab8`, built from source on December 5, 2026 UTC, and on the released Python package 2.2.0 (`py-2.2.0`, `08b2814`). The weighted rolling sources are byte-identical between the two revisions. The machine used Python 3.14 and NumPy 2.5.5. [Pinned kernel](https://github.com/pola-rs/polars/blob/bb50785ef016b8eddbf5c637c9ee31761558aab8/crates/polars-compute/src/rolling/no_nulls/mod.rs#L139-L154) · [Source verification](evidence/source-check.txt)

```python
import numpy as np
import polars as pl

kelvin = pl.Series(np.array([293.15, 293.17, 293.14, 293.16, 293.18, 293.15], dtype=np.float32))
print(kelvin.rolling_var(3, weights=[1.0, 2.0, 1.0]).to_list())
# [None, None, 0.0078125, -0.0078125, 0.0, 0.0]; exact values are about 1.7e-4 to 2.0e-4
print(kelvin.rolling_std(3, weights=[1.0, 2.0, 1.0]).to_list())
# [None, None, 0.088..., nan, 0.0, 0.0]
```

The weighted path always uses the population definition, whatever `ddof` is passed ([pola-rs/polars#17103](https://github.com/pola-rs/polars/issues/17103)). The [standalone reproducer](reproduce.py) therefore compares against the weighted population variance Σw(x − m)²/Σw, with m = Σwx/Σw, evaluated in exact rational arithmetic on the binary values Polars receives. Unit weights must reproduce the unweighted population variance, which Polars computes with a separate, stable kernel.

| Data | Weights | Window end | Exact weighted variance | Weighted `rolling_var` | Weighted `rolling_std` | Unweighted `rolling_var(ddof=0)` |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| Float32 temperatures, K | `[1, 2, 1]` | 2 | 1.688e-4 | 0.0078125 | 0.0884 | 1.556e-4 |
| Float32 temperatures, K | `[1, 2, 1]` | 3 | 1.687e-4 | −0.0078125 | NaN | 1.555e-4 |
| Float32 temperatures, K | `[1, 2, 1]` | 4 | 1.998e-4 | 0 | 0 | 2.664e-4 |
| Float32 temperatures, K | `[1, 1, 1]` | 2 | 1.556e-4 | 0 | 0 | 1.556e-4 |
| Float32 temperatures, K | `[1, 1, 1]` | 4 | 2.664e-4 | −0.0078125 | NaN | 2.664e-4 |
| Float64, 1e9 + [0.3, 0.1, 0.2, 0.25] | `[1, 1, 1, 1]` | 3 | 0.0054687 | −256 | NaN | 0.0054687 |
| Float64, [−5, −5] | `[1, 2]` | 1 | 0 | −3.55e-15 | NaN | 0 |
| Float64 control, [0.3, 0.1, 0.2, 0.25] | `[1, 1, 1, 1]` | 3 | 0.0054688 | 0.0054688 | 0.0740 | 0.0054688 |

[Baseline output on main](evidence/repro-head.txt) · [Patched output](evidence/repro-patched.txt) · [Release 2.2.0 output](evidence/repro-release-2.2.0.txt)

A randomized comparison called Polars on 20,000 windows of 2–8 values, with offsets from 10⁻³ to 10⁹ (10⁵ for float32) and relative spreads from 10⁻⁶ to 1, and compared each result with the exact weighted variance. On main the worst relative error was 52.6 in float64 and 6.3 × 10⁸ in float32, with 3 and 3,466 negative variances respectively. With the patch the worst relative errors were 5.6 × 10⁻¹⁶ and 1.4 × 10⁻⁶, with no negative results. The float32 maximum occurs for two values one unit in the last place apart. [Comparison script](randomized.py) · [Main](evidence/randomized-head.txt) · [Patched](evidence/randomized-patched.txt)

## Cause and draft fix

`compute_var_weights` accumulates Σwx² and Σwx in one pass and returns Σwx²/Σw − m². For float32 values near 293, x² is near 8.6 × 10⁴, where adjacent float32 numbers are 0.0078125 apart. The true variance, about 1.7 × 10⁻⁴, is far below that spacing, so the subtraction returns a multiple of 0.0078125 that is unrelated to the data. The same happens in float64 near 10⁹: x² is near 10¹⁸, where adjacent binary64 numbers are 128 apart, and the −256 in the table is two such steps.

The draft computes the weighted mean first and then accumulates the weighted squared deviations, with the standard correction term for rounding error in the mean: (Σw d² − (Σw d)²/Σw)/Σw with d = x − m. The correction term can round slightly below zero when all values in a window are equal, so the draft clamps negative results to zero without changing NaN. The kernel already visits every value of each window for every output, so the cost stays linear in the window length. A run of 20,000 constant windows with random weights produced no negative variances after the patch.

The regression places three values `[0, 1, 2] · step + offset` in each window with weights `[1, 2, 1]`, so the exact weighted variance is step²/2 for any offset. It uses offset 2³⁰ with step 1 in float64, and offset 2¹² with step 0.25 in float32. The test sits beside the existing unweighted stability test in `tests/unit/operations/rolling/test_rolling.py`. A second test checks that `[-5, -5]` with weights `[1, 2]`, and a single value with `min_samples=1`, have zero variance and standard deviation. All three cases fail on main and pass with the patch. All Python test modules that exercise rolling weights (`tests/unit/operations/rolling`, `tests/unit/operations/test_rolling.py` and `tests/unit/streaming/test_streaming_rolling.py`) finished with **3 failed and 550 passed** on main, the failures being the new cases, and **553 passed** with the patch. The Rust unit tests were not run. [Draft patch and regression](fix.patch) · [Before](evidence/test-head.txt) · [After](evidence/test-patched.txt) · [Modules before](evidence/modules-head.txt) · [Modules after](evidence/modules-patched.txt) · [Commands](evidence/commands.md)

## Upstream status

A December 5, 2026 UTC search of Polars issues, pull requests and the kernel's commit history found related work on weighted and negative rolling variances, but no report or fix for this cancellation in the weighted path. [Search results](evidence/upstream-check.txt)

- [Issue #17103](https://github.com/pola-rs/polars/issues/17103) (open) reports that `ddof` is ignored when weights are passed. It concerns the divisor, not the cancellation. The kernel comment states that the population definition is intentional.
- [PR #9609](https://github.com/pola-rs/polars/pull/9609) introduced the current weighted variance after [issue #8941](https://github.com/pola-rs/polars/issues/8941) showed that the earlier weighting was incorrect. The discussion concerned weight normalization.
- [Issue #4301](https://github.com/pola-rs/polars/issues/4301) and [issue #21677](https://github.com/pola-rs/polars/issues/21677) reported negative unweighted rolling variances and NaN standard deviations. Their fixes concern the unweighted moment kernel, which the weighted path does not use.
- [PR #24596](https://github.com/pola-rs/polars/pull/24596) fixed a panic for zero total weight in the same function and kept the one-pass formula.

[Registry review #89](https://github.com/1337isnot1337/scientific-correctness/issues/89)
