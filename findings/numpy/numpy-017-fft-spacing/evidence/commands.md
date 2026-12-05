# Reproducing the sample-spacing result

Use an isolated environment. For the published release, run the following from the finding directory.

```sh
python -m pip install numpy==2.5.5
python reproduce.py
python evidence/independent_reference.py
```

For the native development baseline, check out commit `c8fa8d8b9a58d4286e5d6d8865da6011c46d45cf` in `NUMPY_SOURCE`. Install NumPy's build and test dependencies and build its wheel. Run the examples from outside this checkout. Set `CASE` to the absolute path of the finding directory. [Build instructions](https://numpy.org/devdocs/building/index.html) · [Installed file verification](source-check.txt)

```sh
git -C "$NUMPY_SOURCE" apply --include='numpy/fft/tests/test_helper.py' "$CASE/fix.patch"
```

Refresh the installed tests and run the focused regression command in the development environment.

```sh
python -m pytest -q --pyargs numpy.fft.tests -k frequency_bins
```

Apply the implementation, refresh the installed files, and then run the examples, focused tests and neighboring FFT suite.

```sh
git -C "$NUMPY_SOURCE" apply --include='numpy/fft/_helper.py' "$CASE/fix.patch"
# After reinstalling
python "$CASE/reproduce.py"
python "$CASE/evidence/independent_reference.py"
python -m pytest -q --pyargs numpy.fft.tests -k frequency_bins
python -m pytest -q --pyargs numpy.fft.tests
```

The recorded run used separate copies of the locally built wheel for each stage. Only the affected Python files and tests changed. The patch applied independently to the pristine checkout, and those files matched the copies installed for the patched run. For the downstream release example, add SciPy 1.18.1 to the release environment and run `python evidence/scipy_downstream.py`.
