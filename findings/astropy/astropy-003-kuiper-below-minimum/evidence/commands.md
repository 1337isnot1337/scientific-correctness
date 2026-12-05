# Commands

Run on Arch Linux x86_64 with Python 3.14.10, NumPy 2.5.5 and SciPy 1.18.1, on December 5, 2026 UTC.

## Released package

```sh
python3 -m venv .venv
.venv/bin/pip install astropy==8.0.3 scipy numpy mpmath
.venv/bin/python reproduce.py > evidence/repro-release-8.0.3.txt
```

## Development build of main

```sh
git clone --depth 1 --filter=blob:none https://github.com/astropy/astropy.git src   # 49b93477f921b42e10541771cf1525d27efc5fcb
python3 -m venv main-venv
main-venv/bin/pip install scipy mpmath pytest pytest-astropy-header pytest-doctestplus pytest-remotedata hypothesis
cd src && MAKEFLAGS=-j8 ../main-venv/bin/pip install -e '.[test]' && cd ..
```

The shallow clone gives the version string `0.1.dev1+g49b93477f`. The editable install imports `src/astropy`.

## Baseline (test hunk only)

```sh
main-venv/bin/python reproduce.py > evidence/repro-head.txt
git -C src apply --include='astropy/stats/tests/*' ../fix.patch
cd src
../main-venv/bin/python -m pytest -p no:cacheprovider --tb=short -q astropy/stats/tests/test_funcs.py -k "below_minimum or identical_samples"
../main-venv/bin/python -m pytest -p no:cacheprovider -q astropy/stats
```

## Patched

```sh
git -C src apply --exclude='astropy/stats/tests/*' ../fix.patch
main-venv/bin/python reproduce.py > evidence/repro-patched.txt
cd src
../main-venv/bin/python -m pytest -p no:cacheprovider --tb=short -q astropy/stats/tests/test_funcs.py -k "below_minimum or identical_samples"
../main-venv/bin/python -m pytest -p no:cacheprovider -q astropy/stats
../main-venv/bin/python -m ruff check astropy/stats/funcs.py astropy/stats/tests/test_funcs.py
../main-venv/bin/python -m ruff format --check astropy/stats/funcs.py astropy/stats/tests/test_funcs.py
```
