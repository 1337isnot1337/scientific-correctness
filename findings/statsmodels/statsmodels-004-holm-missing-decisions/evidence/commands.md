# Verification commands

Check out statsmodels `64d1362e2ddc1519d11aad0eb9f17fb6fd00d677`. Build and install the wheel into an isolated test environment. The recorded wheel was built with CPython 3.12.3 and NumPy 2.5.5 headers. See the [source record](source-check.txt) for the build identity and runtime.

```sh
git checkout --detach 64d1362e2ddc1519d11aad0eb9f17fb6fd00d677
uv build --wheel --python python3.12
```

Install the test dependency group. Apply the test hunk to both environments and the implementation hunk to the second. Run pytest from outside the source tree. Set `STATSMODELS_INSTALL` to the directory containing the active installed package and `SOURCE_CHECKOUT` to the pinned checkout.

```sh
python -m pytest -q -c "$SOURCE_CHECKOUT/pyproject.toml" \
  "$STATSMODELS_INSTALL/statsmodels/stats/tests/test_multi.py"

python -m pytest -q -c "$SOURCE_CHECKOUT/pyproject.toml" \
  -m 'not slow and not example' "$STATSMODELS_INSTALL/statsmodels/stats/tests"
```

Run `python reproduce.py` with each installed version. Run `python check_reference.py` with the patched installation for the independent Decimal comparison.
