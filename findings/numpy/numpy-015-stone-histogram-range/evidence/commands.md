# Replay

Use a Python 3.14 environment with NumPy's build and test dependencies. Set `case_dir` to the absolute path of the finding. Run these commands outside the NumPy source tree.

```bash
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
python -m pip install numpy==2.5.5
python "$case_dir/reproduce.py"

git clone https://github.com/numpy/numpy.git numpy-src
git -C numpy-src checkout --detach c8fa8d8b9a58d4286e5d6d8865da6011c46d45cf
python -m pip wheel --no-deps --no-build-isolation -w wheels ./numpy-src
python -m zipfile -e wheels/numpy-*.whl baseline
cp -a baseline patched
git -C numpy-src apply --check "$case_dir/fix.patch"
git -C numpy-src apply "$case_dir/fix.patch"

test_file=numpy/lib/tests/test_histograms.py
module=numpy/lib/_histograms_impl.py
cp "numpy-src/$test_file" "baseline/$test_file"
cp "numpy-src/$test_file" "patched/$test_file"
cp "numpy-src/$module" "patched/$module"

export PYTHONPATH="$PWD/baseline"
python "$case_dir/reproduce.py"
python "$case_dir/check_reference.py"
python -m pytest -q -c numpy-src/pyproject.toml "baseline/$test_file" \
  -k 'stone_returns_scored_grid or stone_count_without_width_roundtrip or simple_range'

export PYTHONPATH="$PWD/patched"
python "$case_dir/reproduce.py"
python "$case_dir/check_reference.py"
python -m pytest -q -rs -c numpy-src/pyproject.toml "patched/$test_file"
```

The baseline reference check and focused pytest command each exit with status 1. Both pass on the draft. The validation used a native wheel already built from the same development revision. A clean extraction supplied the unmodified implementation, and a second extraction loaded the patch. The source and wheel comparison is in [build.txt](build.txt).
