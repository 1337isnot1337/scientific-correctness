# Commands

Run on Arch Linux x86_64 with Python 3.14.10, NumPy 2.5.5, SciPy 1.18.1, pandas 3.1.2 and mpmath, on December 5, 2026 UTC.

## Released package

```sh
python3 -m venv .venv
.venv/bin/pip install statsmodels==0.15.0 mpmath
.venv/bin/python reproduce.py > evidence/repro-release-0.15.0.txt
```

## Development build of main

```sh
git clone --depth 1 --filter=blob:none https://github.com/statsmodels/statsmodels.git src   # 64d1362e2ddc1519d11aad0eb9f17fb6fd00d677
python3 -m venv main-venv
main-venv/bin/pip install numpy scipy pandas patsy formulaic pytest pytest-xdist mpmath ruff "cython>=3" "setuptools_scm[toml]>=8" meson-python ninja wheel setuptools
cd src && SETUPTOOLS_SCM_PRETEND_VERSION=0.16.0.dev0 ../main-venv/bin/pip install -e . --no-build-isolation && cd ..
```

The shallow clone reports the version `0.1.dev1+g64d1362e2`. The repository's pytest `addopts` needs `pytest-randomly`, which was not installed, so the runs below override `addopts`.

## Baseline (test hunks only)

```sh
main-venv/bin/python reproduce.py > evidence/repro-head.txt
git -C src apply --include='statsmodels/stats/tests/*' ../fix.patch
main-venv/bin/python -m pytest -p no:cacheprovider -o addopts="" --tb=line -q \
  src/statsmodels/stats/tests/test_statstools.py src/statsmodels/stats/tests/test_diagnostic.py -k "adnorm or test_normality"
main-venv/bin/python -m pytest -p no:cacheprovider -o addopts="" -q -n 8 src/statsmodels/stats
```

## Patched

```sh
git -C src apply --exclude='statsmodels/stats/tests/*' ../fix.patch
main-venv/bin/python reproduce.py > evidence/repro-patched.txt
main-venv/bin/python -m pytest -p no:cacheprovider -o addopts="" --tb=line -q \
  src/statsmodels/stats/tests/test_statstools.py src/statsmodels/stats/tests/test_diagnostic.py -k "adnorm or test_normality"
main-venv/bin/python -m pytest -p no:cacheprovider -o addopts="" -q -n 8 src/statsmodels/stats
main-venv/bin/ruff check src/statsmodels/stats/_adnorm.py src/statsmodels/stats/tests/test_statstools.py src/statsmodels/stats/tests/test_diagnostic.py
```

The runs print a harmless `Unexpected value in sys.prefix` warning from the relative interpreter path; it was filtered from the saved output.
