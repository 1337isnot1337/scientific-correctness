# Replaying the integer-ranking checks

Start in this registry case directory with scikit-learn's development and test dependencies installed. Build the pinned checkout with submodules as needed for your platform. The regression patch changes Python source and tests. [Development build instructions](https://scikit-learn.org/dev/developers/advanced_installation.html)

```sh
case_dir="$PWD"
work=$(mktemp -d)
git clone https://github.com/scikit-learn/scikit-learn.git "$work/source"
git -C "$work/source" checkout --detach 5f8d767e4c65cf91f55486738ddbed226d71c7db
cd "$work"
python -m pip wheel --no-deps -w wheels ./source
for mode in baseline patched related-pr; do
    python -m pip install --no-deps --target "$work/$mode" wheels/scikit_learn-*.whl
done
git -C source apply --check "$case_dir/fix.patch"
git -C source apply "$case_dir/fix.patch"
for mode in baseline patched; do
    cp source/sklearn/metrics/tests/test_ranking.py "$mode/sklearn/metrics/tests/test_ranking.py"
done
cp source/sklearn/metrics/_ranking.py patched/sklearn/metrics/_ranking.py
export SCIPY_ARRAY_API=1 OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
for mode in baseline patched; do
    PYTHONPATH="$work/$mode" python "$case_dir/reproduce.py"
    PYTHONPATH="$work/$mode" python -m pytest -q -c source/pyproject.toml --tb=short \
        "$mode/sklearn/metrics/tests/test_ranking.py"
done
PYTHONPATH="$work/patched" python "$case_dir/verify_controls.py"
curl -fsSL https://raw.githubusercontent.com/scikit-learn/scikit-learn/c9766460ed15375ed8972b7431df3c462c901e0c/sklearn/metrics/_ranking.py \
    -o related-pr/sklearn/metrics/_ranking.py
PYTHONPATH="$work/related-pr" python "$case_dir/reproduce.py"
```

The recorded runs used separate extractions of the same native development wheel, SHA-256 `e41bd9459d8031be7caeea594ca24384341dbb756a494d75cabae5b9307c9b86`. The baseline ranking module and its original tests matched the pinned source byte for byte. Applying the archived patch in a clean checkout reproduced both patched files byte for byte. Ruff lint and format checks passed on those two files.

The independent check compares DCG and NDCG to explicit averages over tied permutations with relative tolerance 3 × 10⁻¹⁵ and absolute tolerance 10⁻¹⁵. LRAP uses a rational reference counted directly from the original scores. Its relative tolerance is 10⁻¹⁵ except on float32, where SciPy returns float32 ranks and the test allows two float32 machine epsilons. The twelve new upstream-style tests require exact equality.
