# Replaying the discrete Laplace moment checks

Start in this case directory with a SciPy development environment, its build and test dependencies, and Sphinx. Install from a clean recursive checkout and run the Python commands outside its source tree. [SciPy build instructions](https://docs.scipy.org/doc/scipy/building/index.html)

```sh
case_dir="$PWD"
work=$(mktemp -d)
git clone https://github.com/scipy/scipy.git "$work/scipy"
git -C "$work/scipy" checkout --detach 9ab5b97f7ac7fa68a509d511010999a590abf2ef
git -C "$work/scipy" submodule update --init --recursive
cd "$work"
python -m pip install --no-build-isolation --no-deps -e scipy
python -c 'import scipy; print(scipy.__version__, scipy.version.git_revision)'
python "$case_dir/reproduce.py"
git -C scipy apply --check "$case_dir/fix.patch"
test_file=scipy/stats/tests/test_distributions.py
git -C scipy apply --include="$test_file" "$case_dir/fix.patch"
run_tests() {
    python -m pytest -q --tb=short -c scipy/pyproject.toml \
        "scipy/$test_file::TestDLaplace" \
        scipy/scipy/stats/tests/test_discrete_distns.py \
        scipy/scipy/stats/tests/test_discrete_basic.py
}
run_tests  # five new failures on the baseline
git -C scipy apply --exclude="$test_file" "$case_dir/fix.patch"
run_tests  # 506 passed
python "$case_dir/reproduce.py"
python "$case_dir/verify_controls.py"

mkdir tutorial-check
cp scipy/doc/source/tutorial/stats/discrete_dlaplace.rst tutorial-check/index.rst
echo 'project = "Discrete Laplace formula check"' > tutorial-check/conf.py
sphinx-build -q -W -b html tutorial-check tutorial-html
```

For the recorded tests, two separate copies of the native `9ab5b97` development runtime imported the baseline and patched modules. Its compiled components came from `5d9605d`; the sole upstream change between the commits was an unrelated linear-programming test. The baseline distribution implementation and infrastructure matched the `9ab5b97` source byte for byte. A separate application of the saved patch reproduced both tested Python files and the revised tutorial file byte for byte. Ruff passed on the changed Python files with SciPy's lint configuration. [Upstream revision comparison](https://github.com/scipy/scipy/compare/5d9605d01d086dbaa1f41f48636f39adabca85af...9ab5b97f7ac7fa68a509d511010999a590abf2ef)

The 520-digit Decimal reference evaluates the second and fourth central moments and standardizes afterward. The independent probability-sum check accumulates mass, second moment and fourth moment separately on the integer support. For shapes of at least ⅛, the last term is beyond 180 exponential decay units. Values are compared after rounding the references to float64, using relative tolerance 4 × 10⁻¹⁴ and zero absolute tolerance.
