# Replay

Use Python 3.12 and an environment containing scikit-learn's build and test dependencies plus `array-api-strict`. Set `case_dir` to the absolute directory containing this report. Run each Python command outside the source checkout so imports come from the selected wheel.

```bash
export SCIPY_ARRAY_API=1 OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
python -m pip install scikit-learn==1.9.1
python "$case_dir/reproduce.py"

git clone https://github.com/scikit-learn/scikit-learn.git sklearn-src
git -C sklearn-src checkout --detach cd3a99f59da7d2b328ecd80b2de4b1acb0062103
python -m pip wheel --no-deps --no-build-isolation -w wheels ./sklearn-src
python -m zipfile -e wheels/scikit_learn-*.whl head-runtime
cp -a head-runtime patched-runtime
git -C sklearn-src apply --check "$case_dir/fix.patch"
git -C sklearn-src apply "$case_dir/fix.patch"

test_file=sklearn/metrics/cluster/tests/test_unsupervised.py
module=sklearn/metrics/cluster/_unsupervised.py
cp "sklearn-src/$test_file" "head-runtime/$test_file"
cp "sklearn-src/$test_file" "patched-runtime/$test_file"
cp "sklearn-src/$module" "patched-runtime/$module"
export PYTHONPATH="$PWD/head-runtime"
python "$case_dir/reproduce.py"
python -m pytest -q -c sklearn-src/pyproject.toml "head-runtime/$test_file" -k davies_bouldin
python "$case_dir/check_reference.py"

export PYTHONPATH="$PWD/patched-runtime"
python "$case_dir/reproduce.py"
python -m pytest -q -c sklearn-src/pyproject.toml patched-runtime/sklearn/metrics/cluster/tests
python "$case_dir/check_reference.py"
```

The focused pytest command and reference checker each exit with status 1 on the unmodified implementation. Both pass on the draft. The captured native wheel was built with six compile jobs. The test and implementation files copied into its patched runtime matched the result of applying the patch to a separate clean checkout byte for byte.
