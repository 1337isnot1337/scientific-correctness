# Replaying the integer-coordinate gradient check

Start in this case directory. Use a Python environment with NumPy’s build and test requirements. The recorded development wheel used CPython 3.14.10 on x86-64 Linux and had SHA-256 `f500937df118d4b25e1e441b10b59164e9772afa4e5d905fb99c0c18f3913f4b`. [NumPy build instructions](https://numpy.org/devdocs/building/index.html)

```sh
case_dir="$PWD"
work=$(mktemp -d)
git clone https://github.com/numpy/numpy.git "$work/source"
git -C "$work/source" checkout --detach a595280102bbf157cd583a72df75d3ac9bfc7181
git -C "$work/source" submodule update --init --recursive
cd "$work"
python -m pip wheel --no-deps --wheel-dir wheels ./source
for mode in baseline patched related before-merge; do
    python -m pip install --no-deps --target "$work/$mode" wheels/numpy-*.whl
done
git -C source apply --check "$case_dir/fix.patch"
git -C source apply "$case_dir/fix.patch"
impl=numpy/lib/_function_base_impl.py
test_file=numpy/lib/tests/test_function_base.py
cp "source/$impl" "patched/$impl"
for mode in baseline patched; do
    cp "source/$test_file" "$mode/$test_file"
    PYTHONPATH="$work/$mode" python "$case_dir/reproduce.py"
    PYTHONPATH="$work/$mode" python -m pytest -q --tb=short -c source/pytest.ini "$mode/$test_file"
done
PYTHONPATH="$work/patched" python "$case_dir/verify_controls.py"
```

To compare the earlier upstream code, replace only the implementation module in two separate extracts of the pristine wheel. Their reported package version remains that of the host wheel.

```sh
url=https://raw.githubusercontent.com/numpy/numpy
curl -fsSL "$url/ed92509cee7efca7279b86f9749a3870d535ca8f/$impl" -o "before-merge/$impl"
curl -fsSL "$url/81aafe066eb70830e31d3d26a5fc988e19eb601b/$impl" -o "related/$impl"
PYTHONPATH="$work/before-merge" python "$case_dir/reproduce.py"
PYTHONPATH="$work/related" python "$case_dir/reproduce.py"
PYTHONPATH="$work/related" python "$case_dir/verify_controls.py"
python -m pip install --no-deps --target "$work/release" numpy==2.5.5
PYTHONPATH="$work/release" python "$case_dir/reproduce.py"
```

The recorded stable run used the published CPython 3.14 Linux wheel. Its SHA-256 matched the PyPI metadata, `c48960d420e90cf305cb1fde0d4e6082cc90512cda87a9acf0b6e04e91cf4abe`. The development runtime’s original implementation and test file matched the pinned source byte for byte. Reapplying the saved patch in a fresh checkout reproduced the patched implementation and regression test byte for byte. Ruff passed on both changed files using NumPy’s configuration. [Release metadata](https://pypi.org/project/numpy/2.5.5/)
