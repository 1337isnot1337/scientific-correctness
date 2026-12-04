# Replaying the normal-overlap results

The recorded runs used two native x86-64 Linux builds with GCC 16.2.1. One was Python 3.15.2 built from the official source tarball, SHA-256 `8b5536d280142ecf6cdfe15d12a21ba1c65e300bbf7b28a8d0cdb849575797de`, verified against the release page. The other was CPython main at `47a261dafc5b84bc1e639d017286e51c1a503183`. The numerical references used mpmath 1.4.1. [Python release and hashes](https://www.python.org/downloads/release/python-3152/) · [Development revision](https://github.com/python/cpython/commit/47a261dafc5b84bc1e639d017286e51c1a503183)

Start in this registry case directory and use a host Python with pip to install the pure-Python reference dependency. Run the builds out of tree.

```sh
case_dir="$PWD"
work=$(mktemp -d)
cd "$work"
git clone https://github.com/python/cpython.git source
git -C source checkout --detach 47a261dafc5b84bc1e639d017286e51c1a503183
git -C source worktree add --detach "$work/patched" HEAD
git -C patched apply --check "$case_dir/fix.patch"
git -C patched apply "$case_dir/fix.patch"
python -m pip install --target "$work/deps" mpmath==1.4.1

mkdir build-main
(cd build-main && ../source/configure --without-ensurepip && make -j4)
curl -fsSLO https://www.python.org/ftp/python/3.15.2/Python-3.15.2.tar.xz
echo '8b5536d280142ecf6cdfe15d12a21ba1c65e300bbf7b28a8d0cdb849575797de  Python-3.15.2.tar.xz' | sha256sum -c
tar -xf Python-3.15.2.tar.xz
mkdir build-release
(cd build-release && ../Python-3.15.2/configure --without-ensurepip && make -j4)
PYTHONPATH="$work/deps" build-release/python "$case_dir/reproduce.py"
PYTHONPATH="$work/deps" build-main/python "$case_dir/reproduce.py"

mkdir baseline-module
cp source/Lib/statistics.py baseline-module/
PYTHONPATH="$work/baseline-module:$work/patched/Lib" build-main/python -m unittest -q test.test_statistics
PYTHONPATH="$work/patched/Lib" build-main/python -m unittest -q test.test_statistics
PYTHONPATH="$work/patched/Lib:$work/deps" build-main/python "$case_dir/reproduce.py"
PYTHONPATH="$work/patched/Lib:$work/deps" build-main/python "$case_dir/verify_controls.py"
```

The baseline and draft test commands load the same regression tests on the same native development interpreter. The first imports a byte-identical copy of the original statistics module. The second imports the patched one. A second application of the saved patch to a clean worktree reproduced both tested files byte for byte. Machine-specific working-directory prefixes in the captured test tracebacks were shortened.
