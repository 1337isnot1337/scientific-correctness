# Nanosecond midpoints in pandas interpolation

Two observations separated by two nanoseconds have a midpoint exactly one nanosecond after the first. The example checks both uses of timestamps in a Series. As index coordinates, the timestamps locate measurements of 0 and 2, so the missing measurement should be 1. As observations, the timestamps are themselves the values to be filled. Tested December 4, 2026 with NumPy 2.5.5 and pandas development revision `92363de4d8c16b5c0edd5736ef2ea5e1728de423`. [Revision](https://github.com/pandas-dev/pandas/commit/92363de4d8c16b5c0edd5736ef2ea5e1728de423) · [Runnable example](reproduce.py) · [Output](output.txt)

| Role of timestamps | Method | Starting at 1970-01-01 | Starting at 2025-01-01 | Expected |
| --- | --- | --- | --- | --- |
| Index coordinates | `time`, `index` | 1.0 | 1.0 | 1.0 |
| Observed values | Default linear interpolation | Start + 1 ns | Start + 0 ns | Start + 1 ns |

**Timestamp coordinates.** jluttine reported incorrect interpolation on a DatetimeIndex. An earlier attempted fix was closed, and jbrockmendel's merged implementation shifts sufficiently narrow ranges of large integer coordinates before floating-point conversion. Both coordinate examples above pass on the tested revision. [Original report](https://github.com/pandas-dev/pandas/issues/34601) · [Earlier proposal](https://github.com/pandas-dev/pandas/pull/64800) · [Merged fix](https://github.com/pandas-dev/pandas/pull/70989)

**Timestamp observations.** On modern dates, the interpolator can round away the nanosecond when it passes timestamp values as integer ticks to floating-point interpolation. The 2015 discussion of NaT interpolation already describes loss of precision during numeric conversion, and rinoc's proposed implementation raised the same concern. The modern-date result is retained here as a current reproduction of that earlier concern. [Original feature request](https://github.com/pandas-dev/pandas/issues/11312) · [Precision discussion](https://github.com/pandas-dev/pandas/issues/11701#issuecomment-159925541) · [Earlier implementation proposal](https://github.com/pandas-dev/pandas/pull/11825) · [Tested value path](https://github.com/pandas-dev/pandas/blob/92363de4d8c16b5c0edd5736ef2ea5e1728de423/pandas/core/missing.py#L585-L600)
