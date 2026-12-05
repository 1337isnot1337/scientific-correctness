# NumPy returns a different histogram from the one Stone’s rule selects

For five observations `[0, 0.25, 0.5, 0.75, 1]` over the interval `[0, 2]`, NumPy returns four bins. Two bins uniquely minimize the requested leave-one-out cross-validation score. With four bins the counts are `[2, 2, 1, 0]`. With the winning grid they are `[4, 1]`. This reproduces on NumPy 2.5.5 and the December 4, 2026 development tip. [NumPy documentation](https://numpy.org/doc/stable/reference/generated/numpy.histogram_bin_edges.html) · [Tested revision](https://github.com/numpy/numpy/commit/c8fa8d8b9a58d4286e5d6d8865da6011c46d45cf) · [Build verification](evidence/build.txt)

```python
import numpy as np

x = [0, 0.25, 0.5, 0.75, 1]
counts, edges = np.histogram(x, bins="stone", range=(0, 2))
print(counts.tolist(), edges.tolist())
# NumPy 2.5.5 and main: [2, 2, 1, 0] [0.0, 0.5, 1.0, 1.5, 2.0]
# Minimum-loss grid:    [4, 1]       [0.0, 1.0, 2.0]
```

| Requested interval | Release and main | Exact optimum and draft | Loss at returned count | Minimum loss |
| --- | ---: | ---: | ---: | ---: |
| [0, 1] | 1 bin | 1 bin | −1 | −1 |
| [0, 2] | 4 bins | 2 bins | −2/25 | −13/25 |
| [−1, 3] | 16 bins | 4 bins | 4/5 | −13/25 |

The reference evaluates all 100 candidate histograms in exact rational arithmetic. It assigns the rightmost endpoint to the last bin, integrates the squared histogram density, and subtracts twice the average leave-one-out density at the observations. For sample size $n$, counts $c_j$ and width $h$, these terms give $J=\sum_j c_j^2/(n^2h)-2\sum_j c_j(c_j-1)/(n(n-1)h)$. A lower value wins. Each optimum in the table is unique. [Reproducer and reference](reproduce.py) · [Stone’s paper](https://digicoll.lib.berkeley.edu/record/85658/files/34.pdf) · [Release](evidence/repro-release.txt) · [Main](evidence/repro-main.txt) · [Draft](evidence/repro-patched.txt)

## Where the grid changes

The estimator counts samples in each candidate grid on the **requested interval**. It then divides the **observed data span** by the winning bin count and returns that width. The caller divides the requested span by this width and rounds up. With a data span of 1, a requested span of 2 and a winning count of 2, this reconstructs 4 bins. Even with an inferred range, the conversion can change the count. For `[0.87, 0.13, 0, 0.98, 0.35, 0.09]`, the unique optimum is 7. Evaluating `0.98 / (0.98 / 7)` in float64 gives `7.000000000000001`, so NumPy returns 8. [Stone selector](https://github.com/numpy/numpy/blob/c8fa8d8b9a58d4286e5d6d8865da6011c46d45cf/numpy/lib/_histograms_impl.py#L123-L166) · [Conversion to the final grid](https://github.com/numpy/numpy/blob/c8fa8d8b9a58d4286e5d6d8865da6011c46d45cf/numpy/lib/_histograms_impl.py#L402-L426)

The draft passes the chosen count directly to the edge builder. For $b$ bins on a fixed interval, multiplying the loss by the same positive constant for every candidate gives $b(2n^2-(n+1)\sum_j c_j^2)$. Comparing this integer expression also preserves exact ties. The existing adjustment limiting resolution for integer observations still applies after the search. [Patch and tests](fix.patch) · [Integer-width policy](https://github.com/numpy/numpy/pull/12150)

## Verification

Two new regressions and the existing explicit-range test fail on unmodified main. Three expectations in that existing test recorded the old counts of 8, 80 and 80. Independent evaluation of the actual test samples gives 4, 40 and 40. The draft matched those answers and all 153 additional cases, including clipped observations, empty selections, constant samples and integer observations. NumPy’s histogram test module passed 91 tests and skipped one pre-existing large-memory test. Independent review is open. [Reference checker](check_reference.py) · [Main comparisons](evidence/reference-main.txt) · [Patched comparisons](evidence/reference-patched.txt) · [Baseline tests](evidence/pytest-baseline.txt) · [Patched tests](evidence/pytest-patched.txt) · [Replay instructions](evidence/commands.md) · [Review #84](https://github.com/1337isnot1337/scientific-correctness/issues/84)

On one Linux CPU, nine batches of three calls gave median times of 25.0 ms on main and 25.2 ms on the draft for 20,000 observations. [Timing script](evidence/timing.py) · [Measurements](evidence/timing.txt)

## Earlier reports and fixes

In 2016, issue #7411 and @madphysicist’s merged PR #7416 established that a width estimated from the retained data should extend across the requested range. Those changes predate the Stone selector. In @guoci’s 2018 Stone implementation, @eric-wieser explicitly pointed out that changing the interval shifts its bin edges and that the scored grid must match the returned grid. The merged change passed the processed endpoints into candidate scoring. The later conversion through the data span still occurs on current main. NumPy’s 1.16 release notes describe the feature as selecting the number of bins by cross-validation. [2016 report](https://github.com/numpy/numpy/issues/7411) · [Range fix](https://github.com/numpy/numpy/pull/7416) · [Stone review discussion](https://github.com/numpy/numpy/pull/8923#discussion_r175303182) · [Processed-range follow-up](https://github.com/numpy/numpy/pull/8923#discussion_r187755361) · [Release note](https://github.com/numpy/numpy/blob/c8fa8d8b9a58d4286e5d6d8865da6011c46d45cf/doc/source/release/1.16.0-notes.rst#L185-L193)

The December 4 search covered open and closed issues and PRs, review comments, commit history, release notes, upcoming changes and web results. The earlier authors identified the range-consistency requirement. I found no subsequent report or fix for the post-selection conversion in these examples. [Dated queries and matches](evidence/prior-art.txt)
