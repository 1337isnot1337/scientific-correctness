# Matplotlib drops boundary observations from hexbin marginals

The same two measurements produce a sum of **10** in the main hexagon and **7** in its vertical marginal. The missing measurement lies exactly on the lower edge. With the default mean reduction, the hexagon gives **5** and the marginal gives **7**. On a logarithmic axis with automatically inferred bounds, both end bins can disappear.

Tested on December 4, 2026, at Matplotlib `main` commit `8737c377dd8dd665a3ef08c5712cd1889a99b831`. The development build identified itself as `0.1.0.dev1+unknown.g8737c377d`. Tests used CPython 3.12.15, NumPy 2.5.5 and the Agg backend on x86-64 Linux. [Pinned implementation](https://github.com/matplotlib/matplotlib/blob/8737c377dd8dd665a3ef08c5712cd1889a99b831/lib/matplotlib/axes/_axes.py#L5885-L5912) · [Public API](https://matplotlib.org/stable/api/_as_gen/matplotlib.axes.Axes.hexbin.html)

## Reproduce

```python
from matplotlib.figure import Figure

h = Figure().subplots().hexbin(
    [.5, .5], [0., .25], [3, 7], gridsize=(2, 1), extent=(0, 1, 0, 1),
    marginals=True, reduce_C_function=sum)
print(h.get_array().tolist(), h.hbar.get_array().tolist(), h.vbar.get_array().tolist())
# [10.0] [10.0] [7.0]
```

Both observations fall in the first vertical interval, from 0 to 0.5. Its sum is 3 + 7 = 10 and its mean is 10 / 2 = 5. Moving the first point from 0 to 0.125 keeps it in that interval and makes all three sums agree. A second example uses one count per observation and inferred log bounds. Two observations at 3.1 and one at 22 must populate the first and last of two bins. The main collection counts three observations, but the vertical marginal returns an empty array on this build. [Runnable examples](reproduce.py) · [Baseline output](evidence/baseline-output.txt) · [Patched output](evidence/patched-output.txt)

## Cause and draft fix

Matplotlib assigns marginal indices using `searchsorted(edges, z) - 1`. At the first edge this gives −1, outside the loop over bins. On a log axis, converting an inferred upper limit back to data units can also place it below the largest observation. For 22, the computed bound on this build is 21.999999999999996.

The draft puts observations equal to the explicit lower edge in the first bin. When Matplotlib inferred the extent from the samples, it bounds the indices to the available bins. An existing interior-edge tie still goes into the lower bin. The explicit-extent regression includes both endpoints, an interior tie and the nearest representable value outside each end. [Patch with three regression cases and the updated log-plot reference image](fix.patch)

All three regressions failed on the baseline. The 11 existing hexbin tests passed there, and all 14 passed with the draft. The unpatched log plot matched its upstream PNG pixel for pixel. The patch changed 197 pixels in the two end bars of the vertical marginal. The other three named hexbin reference images rendered identically before and after. [Baseline regressions](evidence/baseline-regressions.txt) · [Baseline suite](evidence/baseline-suite.txt) · [Patched suite](evidence/patched-suite.txt) · [Verification commands](evidence/commands.md)

## Upstream status and prior art

David Stansby’s 2021 fix corrected displaced marginal rectangles and their log geometry. Its diff introduced the indexing expression above. Mihai Babiac’s earlier, unmerged proposal covered several related problems, including observations outside a requested extent and the default reducer for counts. Its proposed indexing also excludes observations equal to the first edge. An earlier proposal by Andras Deak addressed the constant marginal values produced by averaging ones. Jake Bowhay later added an image test for linear-scale marginals. [Merged geometry fix](https://github.com/matplotlib/matplotlib/pull/21039) · [Earlier boundary proposal and closing discussion](https://github.com/matplotlib/matplotlib/pull/18875#issuecomment-1879745173) · [Counting proposal](https://github.com/matplotlib/matplotlib/pull/9171) · [Linear image test](https://github.com/matplotlib/matplotlib/pull/21339)

The December 4 search covered open and closed issues and PRs, their discussions, related code reviews, commit history, release notes and web results. I found no earlier report identifying the missing in-range endpoint or a current fix for it. The 3.5 release record lists the geometry fix and its backport, and the 3.6 record lists the linear image test. Independent review is open. [Search record](evidence/prior-art.json) · [3.5 release record](https://github.com/matplotlib/matplotlib/blob/8737c377dd8dd665a3ef08c5712cd1889a99b831/doc/release/prev_whats_new/github_stats_3.5.0.rst#L393-L394) · [3.6 release record](https://github.com/matplotlib/matplotlib/blob/8737c377dd8dd665a3ef08c5712cd1889a99b831/doc/release/prev_whats_new/github_stats_3.6.0.rst#L428) · [Registry review #44](https://github.com/1337isnot1337/scientific-correctness/issues/44)
