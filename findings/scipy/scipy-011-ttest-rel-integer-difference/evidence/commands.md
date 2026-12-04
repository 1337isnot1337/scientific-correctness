# Reproduction and tests

Run from a SciPy checkout and development installation at `5d9605d01d086dbaa1f41f48636f39adabca85af`. Set `case_dir` to the absolute path of this finding.

```sh
python "$case_dir/reproduce.py"
git apply --include='scipy/stats/tests/*' "$case_dir/fix.patch"
SCIPY_ARRAY_API='["numpy","array_api_strict"]' python -m pytest -q \
    scipy/stats/tests/test_stats.py scipy/stats/tests/test_mstats_basic.py \
    -k 'integer_differences or unsigned_differences_with_mask'
git apply --exclude='scipy/stats/tests/*' "$case_dir/fix.patch"
python "$case_dir/reproduce.py"
SCIPY_ARRAY_API='["numpy","array_api_strict"]' python -m pytest -q \
    scipy/stats/tests/test_stats.py scipy/stats/tests/test_mstats_basic.py \
    -k 'TestTTestRel or TestTTest_1samp or TestTTest1Samp or TestTtest_rel or TestTtest_1samp'
SCIPY_ARRAY_API=1 python "$case_dir/verify_controls.py"
```

The recorded run used CPython 3.14.10 and NumPy 2.5.5. It used isolated copies of a native development installation and copied the two regression test files into both installations. It copied the patched `_stats_py.py` and `_mstats_basic.py` only into the patched installation. For the additional backend runs, select `["dask.array"]` or `["jax.numpy"]` with `SCIPY_ARRAY_API` and use `-k integer_differences` on the `test_stats.py` module. SciPy's JAX test fixture enables 64-bit types.
