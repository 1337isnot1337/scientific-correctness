# Replaying the empirical-distance findings

The stable run used the PyPI wheels for SciPy 1.18.1 and NumPy 2.5.5 under CPython 3.14.10. The development run used a new native build at `cbeb90887cc95b6bf76c7f7c9b3aa8cfcbb7afeb`, GCC 16.2.1, Meson 1.12.1 and scipy-openblas32. The imported statistics module and native HiGHS backend were checked against each runtime directory. The independent reference calculations require only the standard library and NumPy. [Original runtime](baseline-runtime.txt) · [Patched runtime](patched-runtime.txt) · [Building SciPy](https://docs.scipy.org/doc/scipy/building/index.html)

From the finding directory, set the paths below to an empty work directory and Python environments with the appropriate build and test dependencies. Run Python outside the SciPy source tree.

```sh
case_dir="$PWD"
work=$(mktemp -d)
cd "$work"
python -m venv release
release/bin/python -m pip install scipy==1.18.1 numpy==2.5.5
release/bin/python "$case_dir/reproduce.py"

git clone https://github.com/scipy/scipy.git source
git -C source checkout --detach cbeb90887cc95b6bf76c7f7c9b3aa8cfcbb7afeb
git -C source submodule update --init --recursive
git -C source worktree add --detach "$work/replay" HEAD
git -C replay apply --check "$case_dir/fix.patch"
git -C replay apply "$case_dir/fix.patch"
```

Build a native development installation in a dedicated environment using SciPy's build instructions. For the recorded Linux runs, Meson installed the unmodified source into a staging directory. Two separate import roots shared this native build. Only Python files differ in the draft. The original installed statistics module and tests matched the upstream checkout byte for byte before adding the regression tests.

```sh
meson setup build source --buildtype release --prefix /usr -Dblas=scipy-openblas
ninja -C build
DESTDIR="$work/baseline" meson install -C build --no-rebuild
# Adapt the path below to the installed Python version on your system.
base="$work/baseline/usr/lib/python3.14/site-packages"
mkdir patched
cp -a "$base/scipy" patched/
module=scipy/stats/_stats_py.py
suite=scipy/stats/tests/test_stats.py
cmp "$base/$module" "source/$module"
cmp "$base/$suite" "source/$suite"
cp "replay/$suite" "$base/$suite"
cp "replay/$suite" "patched/$suite"
cp "replay/$module" "patched/$module"
selection='empirical_distance_integer or wasserstein or energydistance'
PYTHONPATH="$base" python "$case_dir/reproduce.py"
PYTHONPATH="$base" python -m pytest -q -c source/pyproject.toml "$base/$suite" -k "$selection"
PYTHONPATH="$work/patched" python "$case_dir/reproduce.py"
PYTHONPATH="$work/patched" python -m pytest -q -c source/pyproject.toml "patched/$suite" -k "$selection"
PYTHONPATH="$work/patched" python "$case_dir/verify.py"
PYTHONPATH="$work/patched" python -m pytest -q -c source/pyproject.toml "patched/$suite"
PYTHONPATH="$base" python "$case_dir/evidence/timing.py" "source/$module" "replay/$module"
```

The original implementation failed all 11 new cases and passed the other 152 selected tests. The draft passed all 163. A separate run covered the entire statistics test file. [Full module result](full-module.txt) The patch uses the existing weight validation and probability calculation. The local timing script compares the original and draft implementations on two sample sizes. Its six alternating batches measure one-dimensional Wasserstein calls only. [Timing source](timing.py) · [Timing output](timings.txt)
