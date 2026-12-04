# scikit-learn candidates with close prior reports

The [reproduction](reproduce.py) ran on development wheel 1.10.dev0. The three relevant implementation files matched [main at 5f8d767e4c65](https://github.com/scikit-learn/scikit-learn/commit/5f8d767e4c65cf91f55486738ddbed226d71c7db) byte for byte. [Output](reproduction.txt) · [Source verification](source-check.txt)

## ANOVA translation instability

`f_classif()` gives a negative F statistic and NaN p-value after adding a common offset to every observation. The analytic F statistic stays 13.5, and SciPy returns that result on the same input. Subtracting large uncentered sums of squares can erase or change the sign of the residual used in the F statistic. In 2012, an existing report's follow-up described negative F statistics and NaN p-values after the reporter removed all-zero features. Its data were unavailable, so the specific arithmetic trigger in that report remains unconfirmed. Treat this reproduction as evidence for the existing symptom. [Issue #1469 follow-up](https://github.com/scikit-learn/scikit-learn/issues/1469#issuecomment-11326156)

## Sample-weight scaling changes the D² pinball score

With `y_true=[0,2]`, predictions `[0,0]`, and weight ratio 2:1, the weighted median is 0 and the D² pinball score is 0. Scaling both weights by exactly `2**-60` preserves the values' binary significands and the ratio, but gives a score of 1/3. The absolute epsilon threshold in the shared weighted-percentile helper forces the non-tied quantile into its averaging branch. This demonstrates a distinct numerical mechanism within an already reported failure of scale invariance, where earlier examples discuss cumulative-sum rounding close to a quantile boundary. Treat it as follow-up evidence for the existing topic. [Issue #32289 discussion](https://github.com/scikit-learn/scikit-learn/issues/32289#issuecomment-3344591483) · [PR #31775 discussion](https://github.com/scikit-learn/scikit-learn/pull/31775#issuecomment-3288112176)
