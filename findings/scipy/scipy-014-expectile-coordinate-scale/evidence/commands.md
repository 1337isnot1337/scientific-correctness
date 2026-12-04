# Replaying the expectile checks

Use a development environment with SciPy's build and test dependencies, NumPy, PyTorch CPU and array-api-strict. Start in this registry case directory. Install from the clean upstream checkout using SciPy's editable development build so the same import sees each patch step. Run the Python commands outside the SciPy source tree. [SciPy build guide](https://docs.scipy.org/doc/scipy/building/index.html)

```sh
case_dir="$PWD"
work=$(mktemp -d)
git clone --recurse-submodules https://github.com/scipy/scipy.git "$work/scipy"
git -C "$work/scipy" checkout --detach 9ab5b97f7ac7fa68a509d511010999a590abf2ef
git -C "$work/scipy" submodule update --init --recursive
python -m pip install --no-build-isolation --no-deps -e "$work/scipy"
cd "$work"
python -c 'import scipy; print(scipy.__version__, scipy.version.git_revision)'
python "$case_dir/reproduce.py"
git -C scipy apply --check "$case_dir/fix.patch"
git -C scipy apply --include=scipy/stats/tests/test_stats.py "$case_dir/fix.patch"

export SCIPY_ARRAY_API='["numpy","torch","array_api_strict"]'
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
expectile_tests() {
    python -m pytest -c scipy/pyproject.toml -q --tb=short --disable-warnings \
        scipy/scipy/stats/tests/test_stats.py::TestExpectile \
        scipy/scipy/stats/tests/test_axis_nan_policy.py -k expectile
}
expectile_tests  # 18 new failures on the unpatched implementation
git -C scipy apply --exclude=scipy/stats/tests/test_stats.py "$case_dir/fix.patch"
expectile_tests  # 77 passed, 27 skipped
python "$case_dir/reproduce.py"
python "$case_dir/verify-controls.py"
```

The recorded runs used two isolated copies of a native SciPy development build. During the investigation, main advanced from `5d9605d` to `9ab5b97`. The complete upstream diff changed only `scipy/optimize/tests/test_linprog.py`. We copied that file, regenerated version metadata using SciPy's `tools/building/gitversion.py`, and verified the statistic, axis/NaN wrapper and root solver byte for byte against the new checkout. Applying the published patch there also reproduced the tested implementation and test files byte for byte. Both test runs, both reproducer runs, and the weighted reference checks were repeated. The focused suite selects the expectile tests and the expectile rows of the common axis/NaN tests. SciPy marks array-api-strict unsupported for this function. Ruff passed on both touched source files with SciPy's `tools/linting/lint.toml` configuration. [Upstream revision comparison](https://github.com/scipy/scipy/compare/5d9605d01d086dbaa1f41f48636f39adabca85af...9ab5b97f7ac7fa68a509d511010999a590abf2ef)
