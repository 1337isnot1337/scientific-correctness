# Replaying the weighted-window comparison

Set `case_dir` to the absolute path of this finding. The release reproducer needs pandas and SciPy. Run these commands from a scratch directory outside the pandas source tree.

```sh
python3.12 -m venv release
release/bin/python -m pip install pandas==3.1.2 numpy==2.5.5 scipy==1.18.1
release/bin/python "$case_dir/reproduce.py"
release/bin/python "$case_dir/evidence/known-variance.py"
```

The development run used a native CPython 3.12 build from the pinned commit on Linux x86-64, Meson 1.12.1 and Cython 3.3.2. The tests ran with NumPy 2.5.5, SciPy 1.18.1 and pytest 9.2.0. The recorded import paths establish which copies supplied the Python code and the compiled window functions. [Baseline runtime](main-runtime.txt) · [Patched runtime](patched-runtime.txt)

Use a Linux development environment with a C/C++ compiler, the pinned Python packages, pandas build and test dependencies, Meson, and Ninja. Set its Python interpreter as Meson’s native Python. In this example `python` is the active environment’s interpreter. [pandas build requirements](https://github.com/pandas-dev/pandas/blob/6a5ad6da25e7e16bc928db2102b9c5a2bae21275/pyproject.toml) · [pandas development environment](https://github.com/pandas-dev/pandas/blob/6a5ad6da25e7e16bc928db2102b9c5a2bae21275/environment.yml)

```sh
work=$PWD
rev=6a5ad6da25e7e16bc928db2102b9c5a2bae21275
git clone https://github.com/pandas-dev/pandas.git source
git -C source checkout --detach "$rev"
git -C source worktree add --detach "$work/draft" "$rev"
git -C draft apply --check "$case_dir/fix.patch"
git -C draft apply "$case_dir/fix.patch"
python - <<'PY'
from pathlib import Path
import sys
Path("native.ini").write_text(f"[binaries]\npython = '{sys.executable}'\n")
PY
meson setup build source --native-file native.ini --buildtype release --prefix /usr
ninja -C build
DESTDIR="$work/baseline" meson install -C build --no-rebuild
```

Locate the installed package and copy it once. Only two Python implementation files and one test file change in the draft. Give both import roots the same regressions, and check the original files against the checkout before copying.

```sh
init_file=$(find "$work/baseline" -path '*/pandas/__init__.py' -print -quit)
test -n "$init_file" || exit 1
base=${init_file%/pandas/__init__.py}
suite=pandas/tests/window/test_win_type.py
mkdir "$work/patched"
cp -a "$base/pandas" "$work/patched/"
for f in pandas/core/indexers/objects.py pandas/core/window/rolling.py "$suite"; do
    cmp "source/$f" "$base/$f" || exit 1
    cp "draft/$f" "$work/patched/$f"
done
cp "draft/$suite" "$base/$suite"
export PYTHONPATH="$base"
python -c 'import pandas as pd; from pandas._libs.window import aggregations; print(pd.__git_version__, pd.__file__, aggregations.__file__)'
python "$case_dir/reproduce.py"
python -m pytest -q -c source/pyproject.toml "$base/$suite" \
    -k 'weighted_window_endpoints or weighted_closed_default or weighted_both_triangular'
```

The last command should fail on 26 of the 34 new cases. Then point the interpreter at the patched copy, run the complete window test directory and check independent numerical references. Optional pandas dependencies can affect skip counts. [Baseline failures](baseline-tests.txt) · [Patched suite result](window-suite.txt)

```sh
export PYTHONPATH="$work/patched"
python -c 'import pandas as pd; from pandas._libs.window import aggregations; print(pd.__git_version__, pd.__file__, aggregations.__file__)'
python "$case_dir/reproduce.py"
python "$case_dir/verify.py"
python -m pytest -q -c source/pyproject.toml "$work/patched/pandas/tests/window"
```
