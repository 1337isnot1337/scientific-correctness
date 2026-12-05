# Verification commands

Use pandas main `6a5ad6da25e7e16bc928db2102b9c5a2bae21275`. The run built pandas with CPython 3.12.3, NumPy 2.5.5 headers and runtime, and GCC 13.3.0. Meson was pointed at the NumPy wheel's pkg-config metadata. The shallow checkout generated the version string in the source receipt.

```sh
git checkout --detach 6a5ad6da25e7e16bc928db2102b9c5a2bae21275
python -m pip install meson-python meson Cython versioneer numpy==2.5.5
PKG_CONFIG_PATH="$(numpy-config --pkgconfigdir)" \
    python -m pip wheel --no-build-isolation --no-deps .
```

Use two copies of the installed package. Apply the test hunk to both and the implementation hunks to the second. Set `PANDAS_INSTALL` to the parent of the active installed package and run the tests from outside the source checkout.

```sh
# Baseline
python -m pytest -q "$PANDAS_INSTALL/pandas/tests/reductions/test_stat_reductions.py"

# Patched
python -m pytest -q "$PANDAS_INSTALL/pandas/tests/reductions" \
    "$PANDAS_INSTALL/pandas/tests/test_nanops.py" \
    "$PANDAS_INSTALL/pandas/tests/arrays/integer"
```

Run `python reproduce.py` in both environments from the report directory. Run `python check_reference.py` in the patched environment. Bottleneck 1.6.1 was installed for the recorded run and the independent checker exercises both option settings.
