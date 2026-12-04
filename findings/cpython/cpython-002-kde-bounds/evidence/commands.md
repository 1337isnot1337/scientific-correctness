# Replay on CPython

Both recorded interpreters were native Linux x86-64 builds using GCC 16.2.1. The stable build used the official Python 3.15.2 source, SHA-256 `8b5536d280142ecf6cdfe15d12a21ba1c65e300bbf7b28a8d0cdb849575797de`. The main build used commit `47a261dafc5b84bc1e639d017286e51c1a503183`. All numerical references here use the standard library. [Release and source hashes](https://www.python.org/downloads/release/python-3152/) · [Development revision](https://github.com/python/cpython/commit/47a261dafc5b84bc1e639d017286e51c1a503183)

Start in the finding directory and choose an empty build directory.

```sh
case_dir="$PWD"
work=$(mktemp -d)
cd "$work"
git clone https://github.com/python/cpython.git source
git -C source checkout --detach 47a261dafc5b84bc1e639d017286e51c1a503183
git -C source worktree add --detach "$work/replay" HEAD
git -C replay apply --check "$case_dir/fix.patch"
git -C replay apply "$case_dir/fix.patch"
mkdir build-main
(cd build-main && ../source/configure --without-ensurepip && make -j4)
curl -fsSLO https://www.python.org/ftp/python/3.15.2/Python-3.15.2.tar.xz
echo '8b5536d280142ecf6cdfe15d12a21ba1c65e300bbf7b28a8d0cdb849575797de  Python-3.15.2.tar.xz' | sha256sum -c
tar -xf Python-3.15.2.tar.xz
mkdir build-release
(cd build-release && ../Python-3.15.2/configure --without-ensurepip && make -j4)
build-release/python "$case_dir/reproduce.py"
build-main/python "$case_dir/reproduce.py"
```

Run the new tests against the original module first. The isolated directory takes precedence over the patched library for the `statistics` import. This command should fail.

```sh
mkdir baseline-module
cp source/Lib/statistics.py baseline-module/
PYTHONPATH="$work/baseline-module:$work/replay/Lib" build-main/python -m unittest -q \
    test.test_statistics.TestKDE.test_kde_rounded_support \
    test.test_statistics.TestKDE.test_kde_nanosecond_coordinates
```

Run the complete statistics suite with CPU-intensive tests enabled, then check the public examples and the independent calculations. The two new methods appear by name in the captured test summary.

```sh
PYTHONPATH="$work/replay/Lib" build-main/python -m test -u cpu -v test_statistics
PYTHONPATH="$work/replay/Lib" build-main/python "$case_dir/reproduce.py"
PYTHONPATH="$work/replay/Lib" build-main/python "$case_dir/verify.py"
build-main/python "$case_dir/evidence/timing.py" source/Lib/statistics.py replay/Lib/statistics.py
```

The baseline produced 15 failing subtests. After applying the archived patch to a clean checkout, all 407 tests passed. The independent script compared 295 query points with exact uniform densities and probabilities and checked translation of 156 estimates. The timing script alternates the two implementations and reports the median of eight batches per workload. [Failing tests](baseline-tests.txt) · [Patched suite excerpt](suite.txt) · [Checks](controls.txt) · [Timings](timings.txt)
