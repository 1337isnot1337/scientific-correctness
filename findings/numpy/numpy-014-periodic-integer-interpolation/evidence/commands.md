# Replaying NUMPY-014

Set `case_dir` to the absolute directory containing the report. The recorded release was the published Linux x86-64 CPython 3.14 wheel for NumPy 2.5.5, SHA-256 `c48960d420e90cf305cb1fde0d4e6082cc90512cda87a9acf0b6e04e91cf4abe`. [Release metadata](https://pypi.org/project/numpy/2.5.5/) · [Release runtime](release-runtime.txt)

```sh
python3.14 -m venv release
release/bin/python -m pip install numpy==2.5.5
release/bin/python "$case_dir/reproduce.py"
```

For development, start outside a NumPy checkout in a fresh environment with NumPy's build and test requirements. The recorded run used CPython 3.14.10. Its native wheel had SHA-256 `6a985940e4771dac625c28d2199860f22b8abd0074add94da4cd5329a9eca8d5`. The original Python source files matched the wheel before introducing the new tests. [NumPy build guide](https://numpy.org/devdocs/building/index.html) · [Pinned source](https://github.com/numpy/numpy/tree/c8fa8d8b9a58d4286e5d6d8865da6011c46d45cf)

```sh
set -eu
work=$PWD
rev=c8fa8d8b9a58d4286e5d6d8865da6011c46d45cf
git clone https://github.com/numpy/numpy.git source
git -C source checkout --detach "$rev"
git -C source submodule update --init --recursive
python -m pip wheel --no-deps -w wheels ./source
python -m pip install --no-deps --target baseline wheels/numpy-*.whl
cp -a baseline patched
git -C source worktree add --detach "$work/draft" "$rev"
git -C draft apply --check "$case_dir/fix.patch"
git -C draft apply "$case_dir/fix.patch"
for f in $(git -C draft diff --name-only); do
    cmp "source/$f" "baseline/$f"
    cp "draft/$f" "patched/$f"
    case "$f" in */tests/*) cp "draft/$f" "baseline/$f" ;; esac
done
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
for root in baseline patched; do
    export PYTHONPATH="$work/$root"
    python -c 'import numpy as np; print(np.__file__, np.version.git_revision)'
    python "$case_dir/reproduce.py"
    python "$case_dir/evidence/compatibility.py" > "$root-compatibility.json"
    python "$case_dir/evidence/timing.py"
    if python -m pytest -q -c source/pytest.ini "$root/numpy/lib/tests/test_function_base.py" \
        -k 'periodic_integer_coordinates or fractional_period_integer_query or negative_integer_period'
    then
        test "$root" = patched
    else
        status=$?
        test "$status" = 1 && test "$root" = baseline || exit 1
    fi
done
cmp baseline-compatibility.json patched-compatibility.json
export PYTHONPATH="$work/patched"
python "$case_dir/verify.py"
python -m pytest -q -c source/pytest.ini patched/numpy/lib/tests
```
