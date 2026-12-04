# Reproducing the verification

Use a built scikit-learn checkout at `5f8d767e4c65cf91f55486738ddbed226d71c7db`, with its test dependencies. Set `case_dir` to the absolute path of this finding. The captured tests used separate baseline and patched copies of the development build.

```sh
python "$case_dir/reproduce.py"
git apply --include='sklearn/metrics/tests/test_classification.py' "$case_dir/fix.patch"
regressions='matthews_corrcoef_rare_class or matthews_corrcoef_preserves_small_nonzero_class or matthews_corrcoef_accumulate_scaled_weights'
python -m pytest -q sklearn/metrics/tests/test_classification.py -k "$regressions"
python -m pytest -q sklearn/metrics/tests/test_classification.py -k "not ($regressions)"
git apply --include='sklearn/metrics/_classification.py' "$case_dir/fix.patch"
python "$case_dir/reproduce.py"
python -m pytest -q sklearn/metrics/tests/test_classification.py -k "$regressions"
python -m pytest -q sklearn/metrics/tests/test_classification.py
SCIPY_ARRAY_API=1 python -m pytest -q sklearn/metrics/tests/test_common.py -k matthews_corrcoef
SCIPY_ARRAY_API=1 python "$case_dir/verify-controls.py"
SCIPY_ARRAY_API=1 python "$case_dir/backend-controls.py" torch
python "$case_dir/limits.py"
```

The optional backend script accepts `torch` and `jax`. On the tested JAX build it stops inside the upstream label encoder. Ruff 0.12.2 passed its lint and format checks for both changed upstream files.
