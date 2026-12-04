# Verification

Check out Matplotlib commit `8737c377dd8dd665a3ef08c5712cd1889a99b831` and install its development build and test dependencies. From the checkout, with the absolute path to this report directory assigned to `case_dir`, use the following commands. An editable build imports the Python implementation directly from the checkout.

```sh
export MPLBACKEND=Agg
python "$case_dir/reproduce.py"
git apply --include='lib/matplotlib/tests/test_axes.py' "$case_dir/fix.patch"
python -m pytest -q lib/matplotlib/tests/test_axes.py -k 'hexbin_marginal_'
python -m pytest -q lib/matplotlib/tests/test_axes.py -k 'hexbin and not hexbin_marginal_'
git apply --exclude='lib/matplotlib/tests/test_axes.py' "$case_dir/fix.patch"
python "$case_dir/reproduce.py"
python -m pytest -q lib/matplotlib/tests/test_axes.py -k hexbin
```

For the recorded run, separate import directories held copies of the same compiled development build. Before adding the tests, `cmp` verified the implementation and upstream test module against the pinned checkout. The baseline used the upstream PNGs and the patched run used the draft reference PNG. The attached pytest logs include the system FreeType 2.15.0 warning. All four unmodified named hexbin PNGs rendered exactly as shipped in the baseline run, including the text in the log plot.

Comparing decoded RGBA pixels in the 640 × 480 log plot, all 197 changed pixels had x coordinates 81–101 and y coordinates 73–78 or 407–411 (origin at upper left). Both ranges lie in the vertical marginal. The reference image was regenerated from the patched render and losslessly optimized. The full binary patch passed `git apply --check` against the pinned checkout.
