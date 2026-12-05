# Replay the wide-period checks

Set `review` to the absolute directory containing this report. Follow the original build instructions to produce a clean native wheel at NumPy development commit `c8fa8d8b9a58d4286e5d6d8865da6011c46d45cf`. The recorded setup used Linux x86-64, CPython 3.14.10 and the same source-built wheel as the first investigation. The release check used the published NumPy 2.5.5 wheel. [Native build commands and wheel digests](../../evidence/commands.md) · [Release runtime](runtime-release.txt)

From a scratch directory with the clean source checkout in `source` and its wheel in `wheels/`, prepare three import roots. Each includes the new regressions. Only the Python interpolation implementation differs between them.

```sh
set -eu
work=$PWD
rev=c8fa8d8b9a58d4286e5d6d8865da6011c46d45cf
git -C source worktree add --detach "$work/first-src" "$rev"
git -C source worktree add --detach "$work/combined-src" "$rev"
git -C first-src apply --check "$review/../fix.patch"
git -C first-src apply "$review/../fix.patch"
git -C combined-src apply --check "$review/fix.patch"
git -C combined-src apply "$review/fix.patch"
python -m pip install --no-deps --target clean wheels/numpy-*.whl
cp -a clean first
cp -a clean combined
impl=numpy/lib/_function_base_impl.py
suite=numpy/lib/tests/test_function_base.py
cmp "clean/$impl" "source/$impl"
cmp "clean/$suite" "source/$suite"
cp "first-src/$impl" "first/$impl"
cp "combined-src/$impl" "combined/$impl"
for root in clean first combined; do
    cp "combined-src/$suite" "$root/$suite"
done
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
for root in clean first combined; do
    export PYTHONPATH="$work/$root"
    python -c 'import numpy as np; print(np.__file__, np.version.git_revision)'
    python "$review/reproduce.py"
    if python -m pytest -q -c source/pytest.ini "$root/$suite" -k wide_period
    then
        test "$root" = combined
    else
        status=$?
        test "$status" = 1 && test "$root" != combined || exit 1
    fi
done
for root in first combined; do
    export PYTHONPATH="$work/$root"
    python "$review/evidence/compatibility.py" > "$root-compat.json"
    python "$review/evidence/timing.py"
done
cmp first-compat.json combined-compat.json
export PYTHONPATH="$work/combined"
python "$review/verify.py"
python "$review/../verify.py"
python -m pytest -q -c source/pytest.ini "combined/$suite" \
    -k 'wide_period or periodic_integer_coordinates or fractional_period_integer_query or negative_integer_period'
python -m pytest -q -c source/pytest.ini combined/numpy/lib/tests
```
