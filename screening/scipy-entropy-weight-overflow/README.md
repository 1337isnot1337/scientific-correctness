# SciPy entropy overflows while normalizing large finite weights

On SciPy main [5d9605d01d08](https://github.com/scipy/scipy/commit/5d9605d01d086dbaa1f41f48636f39adabca85af) on December 4, 2026, `scipy.stats.entropy([1e308, 1e308])` returned 0. Both weights are equal, so the normalized probabilities are 0.5 and entropy is `log(2)`, about 0.6931471805599453. The control with `[1., 1.]` returned that value. The `_entropy.py` module was byte-identical between the pinned main and the tested development wheel.

Kiril1Shevtsov's open PR #26810 reports this exact example and adds a scaling correction for Shannon and relative entropy. The case is recorded here to help avoid duplicate investigation. [Replay output](reproduction.txt) · [Tracker and default-branch check](upstream-check.txt) · [Upstream PR #26810](https://github.com/scipy/scipy/pull/26810)
