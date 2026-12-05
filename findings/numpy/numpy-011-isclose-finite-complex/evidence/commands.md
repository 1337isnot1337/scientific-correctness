# Build and verification commands

Start in the registry checkout with CPython 3.14, Ninja, Cython, pytest, Hypothesis, and BLAS/LAPACK development libraries available. The build uses the Meson version vendored at the pinned NumPy revision.

```bash
case_dir="$PWD/findings/numpy/numpy-011-isclose-finite-complex"
work="$(mktemp -d)"
git clone https://github.com/numpy/numpy.git "$work/source"
cd "$work/source"
git checkout --detach c8fa8d8b9a58d4286e5d6d8865da6011c46d45cf
git submodule update --init --recursive --jobs 6
python vendored-meson/meson/meson.py setup build --buildtype=release \
  -Dblas=blas -Dlapack=lapack -Db_ndebug=if-release --prefix="$work/install"
python vendored-meson/meson/meson.py compile -C build -j 5
python vendored-meson/meson/meson.py install -C build --no-rebuild

site_packages="$(find "$work/install" -type d -name site-packages -print -quit)"
mkdir "$work/baseline" "$work/patched"
cp -a "$site_packages/numpy" "$work/baseline/"
cp -a "$site_packages/numpy" "$work/patched/"
git apply --check "$case_dir/fix.patch"
git apply "$case_dir/fix.patch"
test_file="numpy/_core/tests/test_numeric.py"
cp "$test_file" "$work/baseline/$test_file"
cp "$test_file" "$work/patched/$test_file"
cp numpy/_core/numeric.py "$work/patched/numpy/_core/numeric.py"

cd "$work"
baseline="$work/baseline"
patched="$work/patched"
config="$work/source/pytest.ini"
PYTHONPATH="$baseline" python "$case_dir/reproduce.py"
PYTHONPATH="$patched" python "$case_dir/reproduce.py"
PYTHONPATH="$baseline" python -m pytest -q -c "$config" \
  "$baseline/$test_file" -k finite_complex_overflow
PYTHONPATH="$baseline" python -m pytest -q -c "$config" \
  "$baseline/$test_file" "$baseline/numpy/testing/tests/test_utils.py" \
  "$baseline/numpy/ma/tests/test_core.py" -k 'not finite_complex_overflow'
PYTHONPATH="$patched" python -m pytest -q -c "$config" \
  "$patched/$test_file" "$patched/numpy/testing/tests/test_utils.py" \
  "$patched/numpy/ma/tests/test_core.py"
```

The first pytest command is expected to fail on the unpatched copy. Both copies use the same native extensions built at the pinned revision.
