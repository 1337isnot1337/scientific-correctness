# Reproduction and tests

Use a built NumPy checkout at `a595280102bbf157cd583a72df75d3ac9bfc7181` and a Python environment that imports that checkout. Set `case_dir` to the absolute path to this finding.

```sh
python "$case_dir/reproduce.py"
git apply --include='numpy/lib/tests/test_histograms.py' "$case_dir/fix.patch"
python -m pytest -q numpy/lib/tests/test_histograms.py \
    -k 'density_weight_range or density_bin_volume_range'
python -m pytest -q numpy/lib/tests/test_histograms.py numpy/lib/tests/test_twodim_base.py \
    -k 'not (density_weight_range or density_bin_volume_range)'
git apply --include='numpy/lib/_histograms_impl.py' "$case_dir/fix.patch"
python "$case_dir/reproduce.py"
python -m pytest -q numpy/lib/tests/test_histograms.py numpy/lib/tests/test_twodim_base.py
python "$case_dir/verify_controls.py"
```

The recorded comparison used CPython 3.14.10 and isolated copies of a Linux CPU wheel built from the pinned revision. Both copies received the test file. The implementation file in the baseline copy and at the upstream revision had SHA-256 `08ed1128a4da8c072f938aebbc8be11e147628d6273d10c5a8b4e6e54376bf8a`. The Python-only implementation change was copied into the patched installation.
