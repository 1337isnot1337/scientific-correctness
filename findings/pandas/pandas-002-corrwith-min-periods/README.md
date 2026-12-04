# pandas `DataFrame.corrwith` ignores `min_periods` when both inputs are frames

This is a confirmed gap on the current development branch. Two older proposals already supplied `min_periods` to the DataFrame-to-DataFrame calculation. It is recorded here as a previously proposed behavior rather than counted as a new patch candidate.

## Current development reproduction

Run `python reproduce.py` in a pandas development environment with NumPy and SciPy. Column `a` has two pairwise complete observations and column `b` has three. With `min_periods=3`, column `a` should report `NaN`. Instead, Pearson, Spearman, and Kendall all report approximately `1` for both columns. [Development API](https://pandas.pydata.org/docs/dev/reference/api/pandas.DataFrame.corrwith.html)

All six combinations of row or column axis and correlation method failed in a local test on the native editable build of [upstream `main` at `4e25e60`](https://github.com/pandas-dev/pandas/commit/4e25e60b8bf6b16f6c871a757c8b6d55f54f8629). The reproduction and test logs were generated against the original implementation. The `dirty` suffix reflects the presence of the local test during the run. [Current development output](evidence/development.txt) · [Test failures](evidence/before-tests.txt) · [Reproduction test patch](regression.patch)

## Prior art

Closed, unmerged PRs #15573 and #22622 both proposed a `corrwith` implementation that passed `min_periods` for both container types. Merged PR #58231 added the public parameter and passed it only in the Series branch. The vectorized Pearson and rank calculations for two DataFrames still omit it. The December 3, 2026 tracker and changelog searches found these prior attempts and no subsequent merged fix for the DataFrame branch. [2017 proposal #15573](https://github.com/pandas-dev/pandas/pull/15573/files) · [2018 proposal #22622](https://github.com/pandas-dev/pandas/pull/22622/files) · [Merged feature #58231](https://github.com/pandas-dev/pandas/pull/58231/files)

[Review PANDAS-002](https://github.com/1337isnot1337/scientific-correctness/issues?q=is%3Aissue+PANDAS-002+in%3Atitle) · [Default-branch comparison](../../../prior-art/default-branches.md#pandas-002)
