# Native build and regression tests

Use NumPy source at `a595280102bbf157cd583a72df75d3ac9bfc7181` with its pinned build submodules. Set `case_dir` to this finding, `prefix` to a fresh local installation directory, and `baseline` and `patched` to the respective directories containing the installed `numpy` package. The recorded build used the vendored Meson, system Ninja and GCC, and system BLAS and LAPACK.

```sh
git apply --include='numpy/_core/tests/test_umath.py' "$case_dir/fix.patch"
# Copy this test file to the existing baseline install or build the baseline again.
PYTHONPATH="$baseline" python "$case_dir/reproduce.py"
PYTHONPATH="$baseline" python -m pytest -q "$baseline/numpy/_core/tests/test_umath.py" \
    -k sign_complex_finite_range

git apply --include='numpy/_core/src/umath/loops.c.src' "$case_dir/fix.patch"
python vendored-meson/meson/meson.py setup build --prefix="$prefix" \
    --buildtype=release -Dblas=blas -Dlapack=lapack -Db_ndebug=if-release
ninja -C build -j6
python vendored-meson/meson/meson.py install -C build --no-rebuild
PYTHONPATH="$patched" python "$case_dir/reproduce.py"
PYTHONPATH="$patched" python "$case_dir/verify_controls.py"
PYTHONPATH="$patched" python -m pytest -q "$patched/numpy/_core/tests/test_umath.py" \
    "$patched/numpy/_core/tests/test_function_base.py"
```

Run the Python commands from outside the source checkout so Python imports the intended installed package. The baseline suite excluded `sign_complex_finite_range` to check the existing tests separately. The two pytest environments used the same interpreter and test dependencies.
