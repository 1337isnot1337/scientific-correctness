# Replay on NumPy main

The recorded Linux CPU tests used an isolated wheel built from the recursive checkout at `a595280102bbf157cd583a72df75d3ac9bfc7181`. The copies for the baseline, related PR and draft each had a separate import directory. The patch only changes Python source and tests. Starting in this registry case directory, use a Python environment with NumPy's build prerequisites, pytest and Hypothesis. [NumPy build instructions](https://numpy.org/devdocs/building/index.html)

```sh
case_dir="$PWD"
work=$(mktemp -d)
git clone https://github.com/numpy/numpy.git "$work/source"
git -C "$work/source" checkout --detach a595280102bbf157cd583a72df75d3ac9bfc7181
git -C "$work/source" submodule update --init --recursive
cd "$work"
python -m pip wheel --no-deps --wheel-dir wheels ./source
for mode in baseline patched related-pr; do
    python -m pip install --no-deps --target "$work/$mode" wheels/numpy-*.whl
done

git -C source apply --check "$case_dir/fix.patch"
git -C source apply "$case_dir/fix.patch"
cp source/numpy/ma/tests/test_extras.py baseline/numpy/ma/tests/test_extras.py
cp source/numpy/ma/tests/test_extras.py patched/numpy/ma/tests/test_extras.py
cp source/numpy/ma/extras.py patched/numpy/ma/extras.py
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
for mode in baseline patched; do
    PYTHONPATH="$work/$mode" python "$case_dir/reproduce.py"
    PYTHONPATH="$work/$mode" python -m pytest -q -c source/pytest.ini \
        --tb=short "$mode/numpy/ma/tests"
done
PYTHONPATH="$work/patched" python "$case_dir/verify_controls.py"
```

The unpatched implementation is expected to fail the eight new cases. To compare the related upstream proposal, replace only its masked-array extras module and run the same example.

```sh
curl -fsSL https://raw.githubusercontent.com/numpy/numpy/0ee3479f356f4fd288b40166f87a07b613d67a92/numpy/ma/extras.py \
    -o related-pr/numpy/ma/extras.py
PYTHONPATH="$work/related-pr" python "$case_dir/reproduce.py"
```

The recorded wheel was built with CPython 3.14.10 on x86-64 Linux. Its SHA-256 was `f500937df118d4b25e1e441b10b59164e9772afa4e5d905fb99c0c18f3913f4b`. The build source was clean. Reapplying the draft patch in another checkout produced byte-identical implementation and regression-test files. Ruff passed on both modified files with the repository configuration.
