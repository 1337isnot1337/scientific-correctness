# Reproducing the result

The runtime checks used Python 3.14.10 on Linux x86-64. Start in the finding directory with an isolated Python environment.

```sh
python -m pip install "numpy==2.5.5"
python reproduce.py
python evidence/independent_reference.py
```

For the development baseline, check out NumPy commit `c8fa8d8b9a58d4286e5d6d8865da6011c46d45cf` and install its build and test dependencies. Build and install its wheel. Run the examples from outside the NumPy source tree. [NumPy build instructions](https://numpy.org/devdocs/building/index.html) · [Wheel digests](source-check.txt)

In the checkout, set `NUMPY_SOURCE` to the absolute checkout path and `CASE` to the absolute path of this finding. Apply the regression files on their own first.

```sh
git apply --include='numpy/polynomial/tests/*' --include='numpy/typing/tests/*' "$CASE/fix.patch"
```

Refresh the installation of the tests. Run the focused checks against it.

```sh
python -m pytest -q --disable-warnings -p no:cacheprovider --pyargs numpy.polynomial.tests -k 'distinct_clongdouble or getdomain_complex_precision'
```

Apply the implementation and stubs in the same checkout, reinstall, and rerun the focused test. From the finding directory, run the full polynomial suite and both independent comparisons.

```sh
git -C "$NUMPY_SOURCE" apply --include='numpy/polynomial/polyutils.py' --include='numpy/polynomial/polyutils.pyi' "$CASE/fix.patch"
python -m pytest -q --disable-warnings -p no:cacheprovider --pyargs numpy.polynomial.tests
python reproduce.py
python evidence/independent_reference.py
python evidence/compatibility.py
```

For the typing comparison, use mypy 2.4.0 and set `NUMPY_INSTALL` to the directory containing the extracted wheel’s `numpy` directory. Run the assertion file with the corresponding stubs.

```sh
MYPYPATH="$NUMPY_INSTALL" python -m mypy --config-file "$NUMPY_SOURCE/numpy/typing/tests/data/mypy.ini" --num-workers 1 "$NUMPY_INSTALL/numpy/typing/tests/data/reveal/polynomial_polyutils.pyi"
```

The recorded run used separate copies of the extracted native wheel for the baseline, regression-only and patched installations. The edited files matched a fresh application to the pinned source. The example and independent reference print observed and expected quantities; pytest and the typing assertion file enforce the comparisons.
