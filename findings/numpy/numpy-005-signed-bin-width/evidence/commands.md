# Verification commands

Use a built NumPy checkout at `a595280102bbf157cd583a72df75d3ac9bfc7181` and an environment that imports that checkout. Set `case_dir` to the absolute path of the finding. The captured runs used isolated copies of a Linux CPU wheel built from this revision. Both copies included the new tests. Only the patched copy included the production change.

```sh
python "$case_dir/reproduce.py"
git apply --include='numpy/lib/tests/test_histograms.py' "$case_dir/fix.patch"
python -m pytest -q numpy/lib/tests/test_histograms.py -k density_signed_bin
python -m pytest -q numpy/lib/tests/test_histograms.py numpy/lib/tests/test_twodim_base.py -k 'not density_signed_bin'
git apply --include='numpy/lib/_histograms_impl.py' "$case_dir/fix.patch"
python "$case_dir/reproduce.py"
python -m pytest -q numpy/lib/tests/test_histograms.py -k density_signed_bin
python -m pytest -q numpy/lib/tests/test_histograms.py numpy/lib/tests/test_twodim_base.py
python "$case_dir/verify-controls.py"
ruff check numpy/lib/_histograms_impl.py numpy/lib/tests/test_histograms.py
```
