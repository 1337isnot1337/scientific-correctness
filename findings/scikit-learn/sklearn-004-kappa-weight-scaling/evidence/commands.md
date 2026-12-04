# Verification commands

Build scikit-learn at `5f8d767e4c65cf91f55486738ddbed226d71c7db` with its test dependencies. The recorded runs used CPython 3.12.15 on Linux x86-64, NumPy 2.5.5, SciPy 1.18.1 and Array API Strict 2.6.1. Set `case_dir` to the absolute path of the downloaded finding. Run the following in a clean scikit-learn checkout whose Python environment imports that checkout.

```sh
python "$case_dir/reproduce.py"
git apply --include='sklearn/metrics/tests/test_classification.py' "$case_dir/fix.patch"
python -m pytest -q sklearn/metrics/tests/test_classification.py -k 'cohen_kappa_weight_scale or cohen_kappa_rare_class'
python -m pytest -q sklearn/metrics/tests/test_classification.py -k 'not cohen_kappa_weight_scale and not cohen_kappa_rare_class'
git apply --include='sklearn/metrics/_classification.py' "$case_dir/fix.patch"
python "$case_dir/reproduce.py"
python -m pytest -q sklearn/metrics/tests/test_classification.py -k 'cohen_kappa_weight_scale or cohen_kappa_rare_class'
python -m pytest -q sklearn/metrics/tests/test_classification.py
SCIPY_ARRAY_API=1 python -m pytest -q sklearn/metrics/tests/test_common.py -k cohen_kappa
SCIPY_ARRAY_API=1 python "$case_dir/verify-controls.py"
ruff check sklearn/metrics/_classification.py sklearn/metrics/tests/test_classification.py
ruff format --check sklearn/metrics/_classification.py sklearn/metrics/tests/test_classification.py
```

The captured logs use two copies of the development build. Both include the regression tests. Only the copy named `patched-module` includes the implementation change. The separate exact-reference script and reproducer use the same public metric API as the upstream tests.
