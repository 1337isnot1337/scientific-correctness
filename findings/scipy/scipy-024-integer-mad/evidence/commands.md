# Reproducing and testing the timestamp MAD

On x86-64 Linux with CPython 3.14.10, install the released packages in an isolated environment and run from this finding directory.

```sh
python -m pip install numpy==2.5.5 scipy==1.18.1
python reproduce.py
python evidence/verify.py
python evidence/check_range.py
```

For the development baseline, check out SciPy commit `79534f609a31941fc6076542cf0916400f4ac44d` and install its build and test dependencies. Build and install in a separate environment, then rerun the examples from outside the source tree. Set `SOURCE` to the checkout path and `CASE` to this finding. [SciPy build instructions](https://docs.scipy.org/doc/scipy/building/index.html) · [Native build and wheel verification](source-check.txt)

Apply only the tests, refresh the installed tests, and run the focused selection.

```sh
git -C "$SOURCE" apply --include=scipy/stats/tests/test_stats.py "$CASE/fix.patch"
# After refreshing the installed tests, from outside the checkout
python -m pytest -q --pyargs scipy.stats.tests.test_stats -k 'integer_timestamp_deviation or integer_deviation_near_limits'
```

Apply the implementation, refresh the installation, then rerun the focused selection and the following checks.

```sh
git -C "$SOURCE" apply --include=scipy/stats/_stats_py.py "$CASE/fix.patch"
# After refreshing the install
python "$CASE/reproduce.py"
python "$CASE/evidence/verify.py"
python "$CASE/evidence/check_range.py"
python -m pytest -q --pyargs scipy.stats.tests.test_stats
python -m pytest -q --pyargs scipy.stats.tests.test_axis_nan_policy -k median_abs_deviation
```

The recorded native runs used separate installations for the clean, test-only and patched stages. The changed files matched an independent replay of the patch on the pinned source, and native extensions were identical across stages. The primary examples require NumPy and SciPy only. For the optional CPU backend checks in `backends.py`, install JAX, PyTorch, marray, array-api-compat, and array-api-strict as identified in the captured results. Run `SCIPY_ARRAY_API=1 JAX_ENABLE_X64=1 python evidence/backends.py` in that environment. [CPU backend versions and output](backends-patched.txt)
