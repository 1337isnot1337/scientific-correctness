# Commands

Run on Arch Linux x86_64 with Python 3.14.10, NumPy 2.5.5, pytest and pytest-xdist, on December 5, 2026 UTC.

## Released package

```sh
python3 -m venv .venv
.venv/bin/pip install polars==2.2.0 numpy mpmath pandas pytest
.venv/bin/python reproduce.py
.venv/bin/python randomized.py
```

## Development build of main

```sh
git clone --filter=blob:none https://github.com/pola-rs/polars.git src
git -C src checkout bb50785ef016b8eddbf5c637c9ee31761558aab8
python3 -m venv main-venv
main-venv/bin/pip install maturin numpy mpmath pytest pytest-xdist hypothesis pandas pyarrow
cd src
../main-venv/bin/pip install --no-deps -e py-polars
../main-venv/bin/python tools/update-cargo-env.py
# rust-toolchain.toml selects nightly-2026-09-01; default dev profile
VIRTUAL_ENV=$PWD/../main-venv ../main-venv/bin/maturin develop -m py-polars/runtime/polars-runtime-32/Cargo.toml
cd ..
```

The loaded runtime was `src/py-polars/runtime/polars-runtime-32/_polars_runtime_32/_polars_runtime.abi3.so` from this build.

## Baseline (test hunk only)

The test outputs in `test-head.txt` and `modules-head.txt` come from a rebuild with only the test hunk applied, after the patched run.

```sh
main-venv/bin/python reproduce.py > evidence/repro-head.txt
main-venv/bin/python randomized.py > evidence/randomized-head.txt
git -C src apply --include='py-polars/tests/*' ../fix.patch
cd src/py-polars
../../main-venv/bin/python -m pytest -p no:cacheprovider -n 0 --tb=short \
  tests/unit/operations/rolling/test_rolling.py -k test_rolling_var_weights_numerical_stability
../../main-venv/bin/python -m pytest -p no:cacheprovider -n 6 tests/unit/operations/rolling \
  tests/unit/operations/test_rolling.py tests/unit/streaming/test_streaming_rolling.py
```

## Patched

```sh
git -C src apply --exclude='py-polars/tests/*' ../fix.patch
cd src && VIRTUAL_ENV=$PWD/../main-venv ../main-venv/bin/maturin develop -m py-polars/runtime/polars-runtime-32/Cargo.toml && cd ..
main-venv/bin/python reproduce.py > evidence/repro-patched.txt
main-venv/bin/python randomized.py > evidence/randomized-patched.txt
cd src/py-polars
../../main-venv/bin/python -m pytest -p no:cacheprovider -n 0 --tb=short \
  tests/unit/operations/rolling/test_rolling.py -k test_rolling_var_weights_numerical_stability
../../main-venv/bin/python -m pytest -p no:cacheprovider -n 6 tests/unit/operations/rolling \
  tests/unit/operations/test_rolling.py tests/unit/streaming/test_streaming_rolling.py
```
