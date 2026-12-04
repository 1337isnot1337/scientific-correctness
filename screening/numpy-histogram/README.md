# Two previously reported NumPy histogram behaviors

Both examples reproduced on December 4, 2026 on NumPy main `a595280102bbf157cd583a72df75d3ac9bfc7181`. They are recorded here as prior work. [Reproducer](reproduce.py) · [Output](output.txt)

- **Masked observations.** With explicit bin edges, `np.histogram` counts a masked observation in `[0, 1, 1]`, producing counts `[1, 2]`. Passing only the unmasked observations yields `[1, 1]`. Upstream issue #10019 remains open. A proposed change covered masked observations and weights and was closed without merging. [Original issue](https://github.com/numpy/numpy/issues/10019) · [Proposed change and discussion](https://github.com/numpy/numpy/pull/31491)
- **Small weights in a separate bin.** Two observations in distinct bins have weights `2**54` and `1`. NumPy gives the second bin its correct weight of 1 with two generated bins. Passing the identical edges explicitly gives it a weight of 0. The general algorithm subtracts cumulative sums, so the large first-bin weight erases the smaller second-bin contribution. Issues #6040 and #9465 describe the failure. PR #33439 proposed direct accumulation within each bin and closed without merging. [2015 report](https://github.com/numpy/numpy/issues/6040) · [2017 report](https://github.com/numpy/numpy/issues/9465) · [Proposed correction](https://github.com/numpy/numpy/pull/33439)

The separate signed-width finding concerns density normalization with correct unweighted counts. [Signed bin widths](../../findings/numpy/numpy-005-signed-bin-width/README.md)
