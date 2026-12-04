# Replaying the deviance ratio comparison

The recorded development wheel was built from scikit-learn `5f8d767e4c65cf91f55486738ddbed226d71c7db`, the main-branch tip on December 4, 2026. Its SHA-256 was `e41bd9459d8031be7caeea594ca24384341dbb756a494d75cabae5b9307c9b86`. The release check used the published scikit-learn 1.9.1 CPython 3.12 Linux wheel, verified against its PyPI digest `e5d7b18a5b9dca241a74695f3275fa4c895a9dadc72b3d8df5fa9d1083c9b83e`. The environment used CPython 3.12.15, NumPy 2.5.5 and SciPy 2.0.0.dev0+git20261203.80a1a3e. [Build instructions](https://scikit-learn.org/dev/developers/advanced_installation.html) · [Release metadata](https://pypi.org/project/scikit-learn/1.9.1/)

Start in the `ratio-range` directory with the project build and test dependencies installed, including `array-api-strict`.

```sh
case_dir="$PWD"
work=$(mktemp -d)
git clone https://github.com/scikit-learn/scikit-learn.git "$work/source"
git -C "$work/source" checkout --detach 5f8d767e4c65cf91f55486738ddbed226d71c7db
cd "$work"
python -m pip wheel --no-deps -w wheels ./source
for mode in baseline original patched; do
    python -m pip install --no-deps --target "$work/$mode" wheels/scikit_learn-*.whl
done
python -m pip install --no-deps --target "$work/release" scikit-learn==1.9.1
impl=sklearn/metrics/_regression.py
tests=sklearn/metrics/tests/test_regression.py
git -C source apply --check "$case_dir/../fix.patch"
git -C source apply "$case_dir/../fix.patch"
cp "source/$impl" "original/$impl"
git -C source apply -R "$case_dir/../fix.patch"
git -C source apply --check "$case_dir/fix.patch"
git -C source apply "$case_dir/fix.patch"
cp "source/$impl" "patched/$impl"
export SCIPY_ARRAY_API=1 OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
for mode in baseline original patched; do
    cp "source/$tests" "$mode/$tests"
    PYTHONPATH="$work/$mode" python "$case_dir/reproduce.py"
    PYTHONPATH="$work/$mode" python -m pytest -q --color=no -c source/pyproject.toml \
        --tb=short "$mode/$tests" "$mode/sklearn/metrics/tests/test_common.py" \
        -k 'not test_common or deviance or d2_tweedie'
done
PYTHONPATH="$work/release" python "$case_dir/reproduce.py"
PYTHONPATH="$work/patched" python "$case_dir/verify_controls.py"
```

The baseline implementation and its original tests matched the pinned source byte for byte. Applying the saved combined patch to a fresh worktree reproduced the tested implementation and test file byte for byte. Ruff lint and formatting checks passed using scikit-learn’s project configuration.
