# pandas can extrapolate a finite line to infinity with a float32 index

On the December 4, 2026 pandas development version, changing only the storage type of an index from float64 to float32 can change a linearly extrapolated value from −4 to negative infinity. All three coordinates in each example are exactly representable in either type. The observed values and the expected predictions are exactly representable as float64. [Tested pandas revision](https://github.com/pandas-dev/pandas/commit/92363de4d8c16b5c0edd5736ef2ea5e1728de423) · [Registry review](https://github.com/1337isnot1337/scientific-correctness/issues/47)

## Reproduce

```python
import numpy as np
import pandas as pd

h = 2.0**126
x = pd.Index([-3*h, 2*h, 3*h], dtype="float32")
y = pd.Series([np.nan, 1., 2.], index=x)
print(y.interpolate(method="index", fill_value="extrapolate", limit_direction="both").iat[0])
```

The two observations lie on the line `y = x/h - 1`. At `x = -3h` that line gives −4. pandas returns `-inf` with an overflow warning. Another example near zero gives a wrong answer silently. [Public API contract](https://github.com/pandas-dev/pandas/blob/92363de4d8c16b5c0edd5736ef2ea5e1728de423/pandas/core/generic.py#L8348-L8361) · [Runnable examples and exact rational calculation](reproduce.py)

| Prediction | Float32 index | Float64 index | Exact | Float32 warning |
| --- | ---: | ---: | ---: | --- |
| At 1 on the line through (−1, −2) and (2⁻²⁴, 2⁻²⁴ − 1) | 5.9604641222676946e−8 | 0 | 0 | None |
| At 2h on the line through (−3h, 0) and (h, 4) | 4 | 5 | 5 | Overflow |
| At −3h on the line through (2h, 1) and (3h, 2) | −∞ | −4 | −4 | Overflow |

## Cause and proposed fix

The extrapolator subtracts the index coordinates in their original dtype and then converts the span and distance to float64. For the first line, the span 1 + 2⁻²⁴ rounds to 1 in float32. In the second and third cases a difference of 4h or 5h overflows float32. Widening the floating-point coordinates before subtraction preserves those differences. The patch adds this conversion to the edge extrapolator and an exact regression test for each prediction. [Original arithmetic](https://github.com/pandas-dev/pandas/blob/92363de4d8c16b5c0edd5736ef2ea5e1728de423/pandas/core/missing.py#L647-L675) · [Draft patch and regression tests](fix.patch)

## Validation

Built pandas `0+untagged.16.g92363de` on Linux x86-64 with CPython 3.12.15 and NumPy 2.5.5. In the Series and DataFrame interpolation test modules, the baseline had three failures, one per new case, and 307 passes. With the draft patch, all 310 passed. Both runs had 22 skips and three expected failures. A separate check matched 336 predictions against exact rational arithmetic across seven coordinate scales, both extrapolation directions, reversed row order, Series and DataFrame, two methods and three index dtypes. [Baseline predictions](evidence/baseline-output.txt) · [Patched predictions](evidence/patched-output.txt) · [Test commands and output](evidence/commands.md) · [Control script](verify-controls.py) · [Control output](evidence/controls.txt)

## Upstream status

In 2020, typorian reported that pandas repeated the nearest observation even when asked to extrapolate. In November 2026, jbrockmendel added linear extrapolation and handled overflow when subtracting **integer** coordinates. Searches of open and closed issues, pull requests and their discussions, commit history, and development release notes on December 4 found that history. I found no report specifically identifying premature rounding or overflow in the float32 coordinate subtraction. An independent review on December 23, 2026 confirmed the finding and the patch. [Review record](../../../archive/review-2026-12-23/README.md#pandas-004) [Original report](https://github.com/pandas-dev/pandas/issues/31949) · [Merged implementation](https://github.com/pandas-dev/pandas/pull/70981) · [Development release notes](https://github.com/pandas-dev/pandas/blob/92363de4d8c16b5c0edd5736ef2ea5e1728de423/doc/source/whatsnew/v3.2.0.rst#L375) · [Dated search record](evidence/prior-art.json)
