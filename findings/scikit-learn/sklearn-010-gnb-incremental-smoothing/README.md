# scikit-learn applies the wrong variance smoothing across GaussianNB batches

Reproduced on December 4, 2026 (America/Chicago) at scikit-learn main [cd3a99f59da7](https://github.com/scikit-learn/scikit-learn/commit/cd3a99f59da7d2b328ecd80b2de4b1acb0062103). The tests used the current Python source with scikit-learn 1.10.dev0's compiled development wheel, NumPy 2.5.5, and Python 3.12.3. [Source verification](evidence/source-check.txt) · [GaussianNB documentation](https://scikit-learn.org/dev/modules/generated/sklearn.naive_bayes.GaussianNB.html)

## Reproduction and reference

Run `python reproduce.py`. The first batch contains feature values `[0, 2, 8, 10]` with labels `[0, 0, 1, 1]` and `var_smoothing=0.1`. The second batch contains `[-8, 8]`, both labeled 0. The two classes now have empirical population variances 32.75 and 1. The second batch has variance 64, so its smoothing term is 6.4. The two predictive variances should be 39.15 and 7.4 under the implementation's existing per-batch smoothing rule. The standalone reference derives empirical variances with exact fractions and evaluates the one-feature Gaussian posterior independently.

| Quantity after batch 2 | Main | Reference and draft |
| --- | ---: | ---: |
| Class 0 variance used for prediction | 36.8 | 39.15 |
| Class 1 variance used for prediction | 2.7 | 7.4 |
| Posterior probability for class 1 at feature value 7 | 0.60975537 | 0.60088023 |

With the default smoothing and first-batch feature values `[0, 0, 1, 1]`, a second batch of `[-1e12, 1e12]` labeled 0 drives the class 1 predictive variance to zero and both probabilities to NaN. The draft applies the positive smoothing to both classes and returns finite probabilities. [Main output](evidence/repro-head.txt) · [Patched output](evidence/repro-patched.txt)

## Cause and patch

The current update calculates the new batch's epsilon, subtracts it from the previous predictive variances, combines the result with the new observations, and adds the new epsilon back. Those previous variances contain the previous batch's epsilon. Subtracting the new value changes the empirical variability that enters the update. Even an untouched class can lose its small variance during the subtraction and addition. [Current implementation](https://github.com/scikit-learn/scikit-learn/blob/cd3a99f59da7d2b328ecd80b2de4b1acb0062103/sklearn/naive_bayes.py#L433-L514)

The [draft patch](fix.patch) stores the empirical class variances separately and rebuilds the predictive variances by adding the current epsilon. This also preserves empirical spread when a large previous smoothing term rounded it out of the public variance. The draft uses one extra class-by-feature array. Older model state is reconstructed from its stored variance and epsilon on the first subsequent update, within the precision that state retained. The documented per-batch smoothing calculation is preserved.

All four regressions failed on main and passed with the draft. The full naive Bayes module recorded 102 passes and 49 skips. The direct checker gave 192 agreements for NumPy and Array API Strict in float32 and float64, including weighted updates and continuing after a pickle round trip. The generic estimator check had the same outcome in both environments, with one existing Array API namespace failure. [Baseline suite](evidence/test-head.txt) · [Patched suite](evidence/test-patched.txt) · [Test commands](evidence/commands.md) · [Reference checker](check_reference.py) · [Reference results](evidence/reference-check.txt) · [Generic estimator checks](evidence/estimator-checks.txt)

## Upstream status

The December 4 search covered issues, pull requests, indexed comments, release notes, and the original smoothing change. Issue #5314 discusses magnitude dependence under the older fixed smoothing term. Issue #19837 concerns an initial single observation that yields zero smoothing. PRs #33526 and #35022 clarify per-batch smoothing and test its reported value. The search found no report or fix for reusing that new value to undo an older batch's smoothing. [Tracker and diff evidence](evidence/upstream-check.txt) · [Original parameter PR](https://github.com/scikit-learn/scikit-learn/pull/9681) · [Single-observation report](https://github.com/scikit-learn/scikit-learn/issues/19837) · [Documentation and tests PR](https://github.com/scikit-learn/scikit-learn/pull/33526)

## Registry review

[Review #80](https://github.com/1337isnot1337/scientific-correctness/issues/80)

This draft includes code written with the assistance of AI. Human review is pending.
