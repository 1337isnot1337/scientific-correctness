# Replay the finding

Check out SciPy commit `5d9605d01d086dbaa1f41f48636f39adabca85af`, install an editable SciPy development build, and install its test dependencies including `array-api-strict`. From the checkout, assign the absolute path to this finding to `case_dir`.

```sh
export SCIPY_ARRAY_API='["numpy","array_api_strict"]'
python "$case_dir/reproduce.py"
git apply --include=scipy/spatial/tests/test_slerp.py "$case_dir/fix.patch"
python -m pytest -q scipy/spatial/tests/test_slerp.py scipy/spatial/tests/test_spherical_voronoi.py

git apply --exclude=scipy/spatial/tests/test_slerp.py "$case_dir/fix.patch"
python "$case_dir/reproduce.py"
python -m pytest -q scipy/spatial/tests/test_slerp.py scipy/spatial/tests/test_spherical_voronoi.py
```

The recorded runs used separate copies of the same native SciPy installation (`2.0.0.dev0+git20261204.5d9605d`) on x86-64 Linux. Before editing, both the implementation and its tests matched the pinned source byte for byte. Both environments received the test changes. The patched environment also received the change to `_geometric_slerp.py`. Applying the archived patch in a clean checkout reconstructed both tested files byte for byte.
