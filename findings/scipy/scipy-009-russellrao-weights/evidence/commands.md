# Reproduction and tests

The pinned checkout is `scipy/scipy@5d9605d01d086dbaa1f41f48636f39adabca85af`. The two implementations are in `scipy/spatial/distance/_distance.py` and `scipy/spatial/distance/src/distance_metrics.h`. Rebuild the compiled extension before running the patched tests.

The commands below assume a SciPy development build at that revision, its test dependencies, a shell at the checkout root, and the absolute path to this report assigned to `case_dir`.

```sh
python "$case_dir/reproduce.py"
git apply --include=scipy/spatial/distance/tests/test_distance.py "$case_dir/fix.patch"
SCIPY_ARRAY_API='["numpy","array_api_strict"]' python -m pytest -q \
    scipy/spatial/distance/tests/test_distance.py \
    -k 'TestRussellrao and (unit_weights_float16 or small_positive_weight)'
git apply --exclude=scipy/spatial/distance/tests/test_distance.py "$case_dir/fix.patch"
# Recompile and install the updated SciPy build, or rebuild the editable installation.
python "$case_dir/reproduce.py"
python "$case_dir/verify-controls.py"
SCIPY_ARRAY_API='["numpy","array_api_strict"]' python -m pytest -q \
    scipy/spatial/distance/tests/test_distance.py
```

The recorded run used a release-mode Meson build and an installation directory for each version. The baseline and the patch used the same compiler, Python interpreter, NumPy installation and OpenBLAS library.

The independent R check sourced the released function from abdiv 0.2.0. Its interface uses unit weights. Download the pinned source file into the working directory and run the following snippet in R. [Source file](https://raw.githubusercontent.com/cran/abdiv/8119de91a112e4e6460036a86b5f0f0a1ebd23d8/R/beta.R) · [Captured output](r-reference.txt)

```r
env <- new.env()
sys.source("abdiv-beta.R", env)
x <- rep(TRUE, 4096)
y <- x
y[4096] <- FALSE
stopifnot(env$russel_rao(x, y) == 1/4096)
```
