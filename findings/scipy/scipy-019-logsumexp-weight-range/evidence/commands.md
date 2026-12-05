# Replay on the current development build

The two isolated test copies used the native build from the robust-slope review at the same upstream revision, `6f9fede65849b39db0dc2526a640e44b2fa08e2c`. The build used Meson 1.12.1 with `-Dblas=scipy-openblas`, GCC 16.2.1, and CPython 3.14.10. The test dependencies included NumPy 2.5.5, pytest 9.2.0, and Array API Strict 2.6.1. [Native build and dependencies](../../scipy-018-robust-integer-slopes/evidence/commands.md)

From this finding directory, point `site_packages` at that installed native build. Use the Python environment containing the test dependencies.

```sh
case_dir="$PWD"
work="$(mktemp -d)"
git clone https://github.com/scipy/scipy.git "$work/source"
git -C "$work/source" checkout --detach 6f9fede65849b39db0dc2526a640e44b2fa08e2c
cd "$work"

module=scipy/special/_logsumexp.py
suite=scipy/special/tests/test_logsumexp.py
mkdir baseline patched
cp -a "$site_packages/scipy" baseline/
cp -a "$site_packages/scipy" patched/
cmp "baseline/$module" "source/$module"
cmp "baseline/$suite" "source/$suite"
git -C source apply --check "$case_dir/fix.patch"
git -C source apply "$case_dir/fix.patch"
cp "source/$suite" "baseline/$suite"
cp "source/$suite" "patched/$suite"
cp "source/$module" "patched/$module"

PYTHONPATH="$PWD/baseline" python "$case_dir/reproduce.py"
PYTHONPATH="$PWD/patched" python "$case_dir/reproduce.py"
export SCIPY_ARRAY_API='["numpy","array_api_strict"]'
PYTHONPATH="$PWD/baseline" python -m pytest -q -c source/pyproject.toml \
  "baseline/$suite" -k finite_weight_ratio_overflow
PYTHONPATH="$PWD/baseline" python -m pytest -q -c source/pyproject.toml \
  "baseline/$suite" -k 'not finite_weight_ratio_overflow'
PYTHONPATH="$PWD/patched" python -m pytest -q -c source/pyproject.toml \
  "patched/$suite"
```

The baseline regression command is expected to fail. The remainder of the module suite passed with the patch on both selected backends.
