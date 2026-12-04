# Verification commands

Start with SciPy at `5d9605d01d086dbaa1f41f48636f39adabca85af` and an isolated scientific Python test environment. The recorded runs used the development wheel and its shared libraries with the target source files verified against the pinned checkout. See [source verification](source-check.txt).

From this report directory, run `python reproduce.py` with the baseline package loaded. With the test hunk from `../fix.patch` applied to the upstream checkout, run the focused suite from the upstream test environment.

```sh
SCIPY_ARRAY_API='["numpy", "array_api_strict"]' python -m pytest -q \
  scipy/stats/tests/test_stats.py -k 'PowerDivergence or Chisquare'
```

Apply the implementation hunk in the same environment and run the full neighboring modules.

```sh
SCIPY_ARRAY_API='["numpy", "array_api_strict"]' python -m pytest -q \
  scipy/stats/tests/test_stats.py scipy/stats/tests/test_contingency.py
```

With the patched package loaded, run the standalone repro and independent checker from this report directory.

```sh
python reproduce.py
SCIPY_ARRAY_API='["numpy", "array_api_strict"]' python check_reference.py
```
