# Reproduction and tests

Use a scikit-learn development installation at `5f8d767e4c65cf91f55486738ddbed226d71c7db` and run from its checkout. Set `case_dir` to the absolute path to this finding.

```sh
python "$case_dir/reproduce.py"
git apply --include='sklearn/*/tests/test_*.py' "$case_dir/fix.patch"
python -m pytest -q sklearn/metrics/tests/test_pairwise.py sklearn/impute/tests/test_knn.py \
    -k excluded_values
git apply --include='sklearn/metrics/pairwise.py' "$case_dir/fix.patch"
python "$case_dir/reproduce.py"
python -m pytest -q sklearn/metrics/tests/test_pairwise.py sklearn/impute/tests/test_knn.py
python "$case_dir/verify_controls.py"
```

The captured runs used CPython 3.12.15 and NumPy 2.5.5. Separate installations used the same native Linux CPU wheel. Both received the test files, and the patched installation also received the implementation file. The existing baseline suite used `-k 'not excluded_values'`.

To repeat the single-thread timing comparison, run the script below in either installation. The positional arguments point to the baseline and patched copies of `sklearn/metrics/pairwise.py`. The script alternates the order within each trial and reports medians over six trials.

```sh
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python "$case_dir/evidence/benchmark.py" \
    "$baseline/sklearn/metrics/pairwise.py" "$patched/sklearn/metrics/pairwise.py"
```
