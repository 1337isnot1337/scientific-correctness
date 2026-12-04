# Replaying the comparisons

Build scikit-learn from commit `5f8d767e4c65cf91f55486738ddbed226d71c7db` in an isolated environment with its test dependencies. For the additional Array API checks, install `array-api-strict` and set `SCIPY_ARRAY_API=1` before importing SciPy. Set `case_dir` to the absolute path of this registry finding. Run the commands below from the scikit-learn checkout with an editable build.

```sh
export SCIPY_ARRAY_API=1 OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
python "$case_dir/reproduce.py"
git apply --check "$case_dir/fix.patch"
git apply --include=sklearn/utils/tests/test_stats.py "$case_dir/fix.patch"
set -- sklearn/utils/tests/test_stats.py sklearn/metrics/tests/test_regression.py \
  sklearn/ensemble/_hist_gradient_boosting/tests/test_binning.py \
  sklearn/preprocessing/tests/test_discretization.py sklearn/preprocessing/tests/test_data.py
python -m pytest -q --tb=short "$@"
git apply --exclude=sklearn/utils/tests/test_stats.py "$case_dir/fix.patch"
python -m pytest -q --tb=short "$@"
python "$case_dir/reproduce.py"
python "$case_dir/verify-controls.py"
```

The recorded runs used separate extractions of the same native scikit-learn 1.10.dev0 wheel, SHA-256 `e41bd9459d8031be7caeea594ca24384341dbb756a494d75cabae5b9307c9b86`. The baseline implementation, regression metrics, quantile transformer and histogram binning source matched the pinned Git files byte for byte. Applying the archived patch in a clean worktree reproduced the tested implementation and test module. [Baseline suite](baseline-tests.txt) · [Patched suite](patched-tests.txt)

The rational controls exercise all 101 integer percentile ranks on four different weight patterns, including zero weights, multiple output columns and positive binary rescalings. They include NumPy and Array API Strict CPU arrays. Zero-weight arrays in the strict backend encounter an existing indexing exception on the unpatched build, so the explicit strict-backend comparisons use positive weights. NumPy covers the zero-weight cases. Two additional NumPy checks verify the lower endpoint when positive weights differ greatly in magnitude. [Control script](../verify-controls.py) · [Observed counts](controls.txt)
