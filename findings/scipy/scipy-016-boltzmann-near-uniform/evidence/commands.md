# Replaying the four-point Boltzmann example

Use a SciPy development environment with its build and test dependencies. Start in the case directory. Run the reproducer outside the SciPy source tree. [SciPy build instructions](https://docs.scipy.org/doc/scipy/building/index.html)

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
test_file=scipy/stats/tests/test_discrete_distns.py
git -C scipy apply --check "$case_dir/fix.patch"
git -C scipy apply --include="$test_file" "$case_dir/fix.patch"
run_tests() {
    python -m pytest -q --tb=short -c scipy/pyproject.toml \
        "scipy/$test_file" scipy/scipy/stats/tests/test_discrete_basic.py
}
run_tests  # five new regressions fail on the baseline
git -C scipy apply --exclude="$test_file" "$case_dir/fix.patch"
run_tests  # 503 passed
python "$case_dir/reproduce.py"
python "$case_dir/verify_controls.py"
```

The recorded runs used two separate copies of the native SciPy development runtime. Compiled libraries came from commit `5d9605d`. Its only source difference from the checked tip was a linear-programming test. The baseline discrete distribution module, its infrastructure and its discrete distribution test file matched the tip byte for byte before adding regressions. A fresh application of the saved patch reproduced the tested implementation and test file byte for byte. Ruff checked the changed files with SciPy’s lint configuration. [Upstream revision comparison](https://github.com/scipy/scipy/compare/5d9605d01d086dbaa1f41f48636f39adabca85af...9ab5b97f7ac7fa68a509d511010999a590abf2ef)

The reference normalizes exponential weights by direct finite summation. The controls use 390 decimal digits at the smallest positive float64 rate to resolve its small skewness before rounding, and 100 digits elsewhere. At a single support point, both standardized moments are undefined. The test modules ran on Linux with the NumPy backend.
