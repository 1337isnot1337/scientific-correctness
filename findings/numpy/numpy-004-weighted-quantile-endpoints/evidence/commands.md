# Reproduction and tests

Build and install NumPy from `a595280102bbf157cd583a72df75d3ac9bfc7181` with its normal test dependencies. Set `case_dir` to the absolute directory containing the finding. Use a development build that imports the files being modified. These runs used two copies of one wheel built from the pinned source. Both copies included the new tests. The patched copy also contained the changed Python implementation.

```sh
python "$case_dir/reproduce.py"
git apply --include='numpy/lib/tests/test_function_base.py' "$case_dir/fix.patch"
python -m pytest -q numpy/lib/tests/test_function_base.py -k weighted_endpoints_positive_support
python -m pytest -q numpy/lib/tests/test_function_base.py numpy/lib/tests/test_nanfunctions.py -k 'not weighted_endpoints_positive_support'
git apply --include='numpy/lib/_function_base_impl.py' "$case_dir/fix.patch"
python "$case_dir/reproduce.py"
python -m pytest -q numpy/lib/tests/test_function_base.py -k weighted_endpoints_positive_support
python -m pytest -q numpy/lib/tests/test_function_base.py numpy/lib/tests/test_nanfunctions.py
python "$case_dir/verify-controls.py"
ruff check numpy/lib/_function_base_impl.py numpy/lib/tests/test_function_base.py
```
