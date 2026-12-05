# Reproducing the unsigned-length result

The recorded run used CPython 3.14.10 on x86-64 Linux. In an isolated environment, run these commands from the finding directory. The small example uses the public API. The independent reference derives the expected labels from exact signed Fourier modes.

```sh
python -m pip install numpy==2.5.5
python reproduce.py
python evidence/independent_reference.py
```

For the development run, check out NumPy commit `c8fa8d8b9a58d4286e5d6d8865da6011c46d45cf`, install its build and test dependencies, and build and install its wheel in a separate environment. Repeat both commands there from outside the source checkout. Set `NUMPY_SOURCE` to the checkout and `CASE` to this finding. [NumPy build documentation](https://numpy.org/devdocs/building/index.html) · [Verified wheel digests](source-check.txt)

```sh
git -C "$NUMPY_SOURCE" apply --include='numpy/fft/tests/test_helper.py' "$CASE/fix.patch"
```

Refresh the installed tests, then run the focused regression from outside the source tree.

```sh
python -m pytest -q --pyargs numpy.fft.tests -k unsigned_length
```

Apply the implementation, refresh the installed package, and run the same regression and the full FFT suite.

```sh
git -C "$NUMPY_SOURCE" apply --include='numpy/fft/_helper.py' "$CASE/fix.patch"
# After reinstalling
python -m pytest -q --pyargs numpy.fft.tests -k unsigned_length
python -m pytest -q --pyargs numpy.fft.tests
python "$CASE/reproduce.py"
python "$CASE/evidence/grid_check.py"
```

For the recorded native-wheel run, the regression-only and patched installations received the edited Python files. Their hashes matched a separate application to the pinned clean source.
