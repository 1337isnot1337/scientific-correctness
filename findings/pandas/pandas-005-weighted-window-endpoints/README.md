# Weighted rolling statistics include observations excluded by the window endpoints

A left-closed rolling window should use only earlier observations when `center=False`. On pandas 3.1.2 and development revision `6a5ad6d`, adding `win_type="boxcar"` makes the sum and mean include the current observation. A boxcar gives every included position weight one, so the expected result is ordinary arithmetic. A forecasting feature calculated this way can use the very measurement it is meant to predict. [Weighted window API contract](https://github.com/pandas-dev/pandas/blob/6a5ad6da25e7e16bc928db2102b9c5a2bae21275/pandas/core/window/rolling.py#L931-L949) · [pandas rolling endpoint guide](https://pandas.pydata.org/docs/user_guide/window.html#rolling-window-endpoints) · [Registry review](https://github.com/1337isnot1337/scientific-correctness/issues/74)

## Reproduce

```python
import pandas as pd

s = pd.Series([1., 2., 100., 4.])
w = s.rolling(2, win_type="boxcar", min_periods=1, closed="left")
print(list(w)[2].tolist())  # [1.0, 2.0]
print(w.sum().iat[2])       # 102.0, expected 3.0
print(w.mean().iat[2])      # 51.0, expected 1.5
```

At label 2, the endpoints are at labels 0 and 2. The middle observation, 2, is in all four intervals. The endpoint policy determines whether 1 and 100 are also included. Changing the 100 to 1000 changes the reported left-window sum to 1002. Its two included observations still sum to 3. [Runnable example](reproduce.py) · [Release output](evidence/release.txt) · [Development output](evidence/main.txt)

| `closed` | Observations yielded by the window at label 2 | Expected sum | Reported sum | Expected mean | Reported mean |
| --- | --- | ---: | ---: | ---: | ---: |
| `right` | 2, 100 | 102 | 102 | 51 | 51 |
| `left` | 1, 2 | 3 | 102 | 1.5 | 51 |
| `both` | 1, 2, 100 | 103 | 102 | 103/3 | 51 |
| `neither` | 2 | 2 | 102 | 2 | 51 |

## Cause and draft patch

Iteration gets its slice from the fixed-window indexer, which applies `closed`. The weighted aggregation path independently generates a weight vector of the nominal width and aligns it to the right endpoint. It reads `center` but skips `closed`. This affects weighted sum, mean, variance, and standard deviation. [Window iterator](https://github.com/pandas-dev/pandas/blob/6a5ad6da25e7e16bc928db2102b9c5a2bae21275/pandas/core/window/rolling.py#L328-L344) · [Fixed-window bounds](https://github.com/pandas-dev/pandas/blob/6a5ad6da25e7e16bc928db2102b9c5a2bae21275/pandas/core/indexers/objects.py#L113-L159) · [Weighted aggregation](https://github.com/pandas-dev/pandas/blob/6a5ad6da25e7e16bc928db2102b9c5a2bae21275/pandas/core/window/rolling.py#L1199-L1230)

The draft uses the same bounds to position the weights and select observations. It proposes one SciPy weight per position in a complete interval. For width two, closing both ends yields three positions and symmetric triangular weights of ½, 1, ½. The boxcar discrepancy can be verified independently of that design choice. The default minimum observation count remains the requested width. An empty interval with `min_periods=0` yields a zero sum and undefined mean. [Draft patch and regressions](fix.patch) · [Patched output](evidence/patched.txt)

## Verification

On the unmodified native development build, 26 of the 34 new regression cases failed. All eight right-closed controls passed. With the draft applied, the full pandas window test directory passed with 9,082 passes, 53 skips and one expected failure. An independent script compared 8,960 scalar results from Series against explicit endpoint inequalities and rational boxcar and triangular weights. It also checked a two-column DataFrame, its time column and empty intervals. The variance and standard deviation checks use uniform weights and `ddof=0`. [Baseline regressions](evidence/baseline-tests.txt) · [Window suite](evidence/window-suite.txt) · [Independent calculation](verify.py) · [Independent output](evidence/independent.txt) · [Replay instructions](evidence/commands.md)

## Upstream status

The December 4, 2026 search covered open and closed issues and pull requests, their discussions, commit history, and release notes. The earlier request for endpoint selection in fixed windows was implemented in pandas 1.2. A later issue clarified why opening both ends can leave too few observations for the default minimum. I found no earlier report or patch specifically addressing ignored endpoints in weighted aggregations. The search terms, matches, and closest threads are recorded for reviewers. [Original request](https://github.com/pandas-dev/pandas/issues/34315) · [Merged implementation](https://github.com/pandas-dev/pandas/pull/37207) · [Minimum observation count](https://github.com/pandas-dev/pandas/issues/39038) · [Dated search record](evidence/prior-art.json)

Weighted variance also has previously reported problems with rotating weights and the sample-variance correction for partial windows. For example, a width-three boxcar gives 1.5 for the sample variance of 1 and 3, where the reference is 2. In September 2026 lucaluo925 described that same two-of-three variance error and proposed a fix. The endpoint draft addresses which observations enter the window. [Variance report](https://github.com/pandas-dev/pandas/issues/54333) · [Standard deviation report](https://github.com/pandas-dev/pandas/issues/53273) · [Earlier explanation](https://github.com/pandas-dev/pandas/issues/54333#issuecomment-5821319059) · [Earlier variance patch](https://github.com/pandas-dev/pandas/pull/70252) · [Observed partial-window variance](evidence/known-variance.txt)
