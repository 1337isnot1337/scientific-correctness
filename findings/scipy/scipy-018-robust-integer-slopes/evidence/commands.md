# Replaying the integer timestamp regressions

Set `case_dir` to the absolute path of this finding. The stable run used the Linux x86-64 SciPy 1.18.1 and NumPy 2.5.5 wheels on CPython 3.14.10.

```sh
python3.14 -m venv release
release/bin/python -m pip install numpy==2.5.5 scipy==1.18.1
release/bin/python "$case_dir/reproduce.py"
```

For the development run, start in a scratch directory and activate a SciPy development environment with NumPy, pytest and the package’s build and test dependencies. The recorded run used GCC, GFortran, Meson, Ninja, scipy-openblas32 and array-api-strict 2.6.1. Set up `PKG_CONFIG_PATH` for the installed BLAS before running Meson. The commands below stage the build under a local directory. [SciPy build guide](https://docs.scipy.org/doc/scipy/building/index.html) · [Pinned source](https://github.com/scipy/scipy/tree/6f9fede65849b39db0dc2526a640e44b2fa08e2c)

```sh
work=$PWD
rev=6f9fede65849b39db0dc2526a640e44b2fa08e2c
git clone https://github.com/scipy/scipy.git source
git -C source checkout --detach "$rev"
git -C source submodule update --init --recursive
git -C source worktree add --detach "$work/draft" "$rev"
git -C draft apply --check "$case_dir/fix.patch"
git -C draft apply "$case_dir/fix.patch"
python - <<'PY'
from pathlib import Path
import sys
Path("native.ini").write_text(f"[binaries]\npython = '{sys.executable}'\n")
PY
meson setup build source --native-file native.ini --buildtype release --prefix /usr -Dblas=scipy-openblas
ninja -C build
DESTDIR="$work/baseline" meson install -C build --no-rebuild
```

Keep the original and patched packages in separate import roots. Both use the same native extensions, and both receive the new regressions. Only the patched copy receives the four changed Python implementation files. Verify the imported revision and the module paths from each root, running from outside the source checkout. [Original runtime](main-runtime.txt) · [Patched runtime](patched-runtime.txt)

```sh
init=$(find "$work/baseline" -path '*/scipy/__init__.py' -print -quit)
test -n "$init" || exit 1
base=${init%/scipy/__init__.py}
mkdir patched
cp -a "$base/scipy" patched/
for path in $(git -C draft diff --name-only); do
    cmp "source/$path" "$base/$path" || exit 1
    cp "draft/$path" "patched/$path"
    case "$path" in */tests/*) cp "draft/$path" "$base/$path" ;; esac
done
export SCIPY_ARRAY_API=1 OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
export PYTHONPATH="$base"
python -c 'import scipy; from scipy.stats import _correlation; print(scipy.version.git_revision, _correlation.__file__)'
python "$case_dir/reproduce.py"
suite="$base/scipy/stats/tests"
python -m pytest -q -c source/pyproject.toml "$suite/test_correlation.py" "$suite/test_mstats_basic.py" \
    -k 'integer_translation or confidence_limits_integer_ties or integer_timestamps_float_response or integer_timestamp_slope'
```

The last command failed on all 14 new cases with NumPy and array-api-strict configured. Switch to the patched copy and run the neighboring tests, shared wrapper tests and reference calculations. Optional backends affect the collection and skip counts. SciPy 2.0 development emits deprecation warnings for the legacy `mstats` entry points. [Baseline failures](regressions-before.txt) · [Estimator suites](estimator-suites.txt) · [Shared wrapper suite](axis-suite.txt)

```sh
export PYTHONPATH="$work/patched"
suite="$work/patched/scipy/stats/tests"
python -c 'import scipy; from scipy.stats import _correlation; print(scipy.version.git_revision, _correlation.__file__)'
python "$case_dir/reproduce.py"
python "$case_dir/verify.py"
python "$case_dir/evidence/intercepts.py"
python -m pytest -q -c source/pyproject.toml "$suite/test_correlation.py" "$suite/test_mstats_basic.py"
python -m pytest -q -c source/pyproject.toml "$suite/test_marray.py" -k slopes_intercepts
python -m pytest -q -c source/pyproject.toml "$suite/test_axis_nan_policy.py"
```
