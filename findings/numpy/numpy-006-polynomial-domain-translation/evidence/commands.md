# Reproduce the comparison

Use a clean checkout of NumPy at `a595280102bbf157cd583a72df75d3ac9bfc7181` and its development and test dependencies. Set `case_dir` to the absolute path of this registry finding. Build NumPy in an editable environment. In that environment, run the following from the NumPy checkout.

```sh
python -c 'import numpy as n; print(n.__version__, n.version.git_revision)'
python "$case_dir/reproduce.py"
git apply --check "$case_dir/fix.patch"
git apply --include=numpy/polynomial/tests/test_polyutils.py "$case_dir/fix.patch"
python -m pytest -q numpy/polynomial/tests
git apply --exclude=numpy/polynomial/tests/test_polyutils.py "$case_dir/fix.patch"
python -m pytest -q numpy/polynomial/tests
python "$case_dir/reproduce.py"
python "$case_dir/verify-controls.py"
```

The recorded runs used two separate extractions of a NumPy development wheel built from the named commit. The implementation and test module in the baseline matched the pinned source byte for byte before adding the regression. Both extractions received the new tests. Only the patched extraction received the changed implementation. The interpreter was CPython 3.14.10 on Linux x86-64. The wheel filename was `numpy-2.7.0.dev0-cp314-cp314-linux_x86_64.whl`, SHA-256 `116b7babe12a71302f82c286e740f7f5d44a2e9556d24fc85a69b0c8726ac366`. [Baseline results](baseline-tests.txt) · [Patched results](patched-tests.txt) · [Exact-reference comparisons](controls.txt)

To repeat the small timing comparison, run the following with the baseline build active and pass the path to the patched implementation. The script alternates both orders and uses the same public Polynomial object and process for both implementations. Times depend on the host and its workload.

```sh
python "$case_dir/verify-timing.py" /path/to/patched/numpy/polynomial/polyutils.py
```
