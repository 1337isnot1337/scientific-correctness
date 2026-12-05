# Reproducing the Canberra distance result

In an isolated environment with CPython 3.14, run from the finding directory.

```sh
python -m pip install numpy==2.5.5 scipy==1.18.1
python reproduce.py
python evidence/verify.py
python evidence/check_grid.py
```

For development, check out SciPy revision `79534f609a31941fc6076542cf0916400f4ac44d` and install the build and test dependencies. Build and install the clean checkout in a second environment. From outside the source checkout, rerun the three commands above. Set `SOURCE` to this checkout and `CASE` to the absolute path of this finding. [SciPy build instructions](https://docs.scipy.org/doc/scipy/building/index.html) · [Hashes for the release wheel, development binaries and patch](source-check.txt)

In a fresh checkout at this revision, first apply only the tests. Refresh the installed tests, then run the focused selection.

```sh
git -C "$SOURCE" apply --include='scipy/spatial/distance/tests/test_distance.py' "$CASE/fix.patch"
python -m pytest -q --pyargs scipy.spatial.distance.tests.test_distance -k 'canberra_finite_scaling or canberra_pairwise_range'
```

Apply the remaining changes in that checkout. Rebuild and reinstall SciPy so the Python implementation and both native distance extensions include the patch.

```sh
git -C "$SOURCE" apply --exclude='scipy/spatial/distance/tests/test_distance.py' "$CASE/fix.patch"
# After rebuilding and reinstalling
python "$CASE/reproduce.py"
python "$CASE/evidence/verify.py"
python "$CASE/evidence/check_grid.py"
python -m pytest -q --pyargs scipy.spatial.distance.tests.test_distance
SCIPY_ARRAY_API=1 python -m pytest -q --pyargs scipy.spatial.distance.tests.test_distance -k canberra
```

The recorded runs compiled and linked both distance extensions separately against clean and patched source using the upstream Meson commands. Each installation used its corresponding Python files. The other native extensions came from commit `6f9fede`; between that revision and `79534f6`, only five Python files changed. See the independent review for additional result checks and backend-specific commands.

For the native weighted sum near overflow, run `python evidence/sum-example.py` on both installations. For the complete boundary sweep run `python evidence/patch-review/rounding_search.py`. Its three-part keys give the exact result class, whether the baseline arithmetic gives a finite number, and whether the observed public result is finite. The script checks that named `pdist` and `cdist` agree for every pair. The repository also includes the explicit output of the clean build.

For the independent range and backend comparisons, use `python evidence/patch-review/check.py` and `python evidence/patch-review/edge.py`. With the respective optional backend installed, use `SCIPY_ARRAY_API=1 JAX_ENABLE_X64=1 python evidence/patch-review/backend.py jax`, or replace `jax` with `torch`, `strict` or `numpy`. To reproduce the same-process timing comparison on Linux, pass the clean and patched package installation directories to `python evidence/compare-speed.py CLEAN_INSTALL PATCHED_INSTALL`.
