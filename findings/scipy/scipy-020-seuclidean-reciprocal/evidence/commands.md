# Reproduction commands

Check out SciPy development commit `6f9fede65849b39db0dc2526a640e44b2fa08e2c`. A source build at that revision can run all the commands below. The captured run used isolated copies of an official SciPy Linux CPython 3.12 development wheel, `2.0.0.dev0+git20261201.9542bb9`, with these files copied from the tested checkout:

```text
scipy/spatial/distance/_distance.py
scipy/_lib/_array_api.py
scipy/_lib/_array_api_docs_tables.py
scipy/_lib/_util.py
scipy/conftest.py
scipy/spatial/distance/tests/test_distance.py
```

The baseline test copy carried the test hunk only. The patched copy carried both hunks. The wheel's native distance sources were unchanged between its build commit and the tested commit. [Source checks](source-check.txt)

Run the standalone reproducer with the development environment in each state:

```sh
PYTHONPATH="$scipy_runtime" "$audit_python" "$finding/reproduce.py"
```

From outside the SciPy source tree, run the same focused regression against both runtime copies and then the complete distance module against the patched copy:

```sh
export SCIPY_ARRAY_API='["numpy","array_api_strict"]'
export PYTHONPATH="$scipy_runtime"
"$audit_python" -m pytest -q \
  "$scipy_runtime/scipy/spatial/distance/tests/test_distance.py" \
  -k small_positive_variance
"$audit_python" -m pytest -q \
  "$scipy_runtime/scipy/spatial/distance/tests/test_distance.py"
```

`$scipy_runtime` is the directory containing the overlaid `scipy` package and `scipy.libs`. `$audit_python` is the Python interpreter from the wheel environment, and `$finding` is this report's directory. A source build already installed in the active environment can omit `PYTHONPATH` and use its own test module.
