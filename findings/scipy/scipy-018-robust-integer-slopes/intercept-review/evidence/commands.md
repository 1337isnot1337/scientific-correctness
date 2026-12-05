# Replaying the intercept checks

Set `review` to this investigation's absolute directory. For the release example, install SciPy 1.18.1 and NumPy 2.5.5 in a fresh CPython 3.14 environment and run `python "$review/reproduce.py"`. For development, build commit `6f9fede65849b39db0dc2526a640e44b2fa08e2c` in a SciPy developer environment with its test dependencies. The earlier investigation records the native build commands. Install array-api-strict 2.6.1 and marray 0.0.12 to reproduce the backend coverage. [Native build setup](../../evidence/commands.md) · [Runtime record](runtime.txt)

Run the following from a scratch directory with the clean pinned checkout at `source`. Set `base` to the directory containing the native build's installed `scipy/` package. The three import roots use the same compiled extensions and the new regression tests. Each receives a different implementation.

```sh
set -eu
work=$PWD
rev=6f9fede65849b39db0dc2526a640e44b2fa08e2c
git -C source worktree add --detach "$work/slope-src" "$rev"
git -C source worktree add --detach "$work/combined-src" "$rev"
git -C slope-src apply --check "$review/../fix.patch"
git -C slope-src apply "$review/../fix.patch"
git -C combined-src apply --check "$review/fix.patch"
git -C combined-src apply "$review/fix.patch"
for root in upstream slope-draft combined; do
    mkdir "$root"
    cp -a "$base/scipy" "$root/"
done
for path in $(git -C combined-src diff --name-only); do
    cp "combined-src/$path" "combined/$path"
    case "$path" in
        */tests/*)
            cp "combined-src/$path" "upstream/$path"
            cp "combined-src/$path" "slope-draft/$path" ;;
        *)
            cmp "source/$path" "upstream/$path"
            cp "slope-src/$path" "slope-draft/$path" ;;
    esac
done
export SCIPY_ARRAY_API=1 OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
for root in upstream slope-draft combined; do
    export PYTHONPATH="$work/$root"
    suite="$PYTHONPATH/scipy/stats/tests"
    python -c 'import scipy; print(scipy.__file__, scipy.version.git_revision)'
    python "$review/reproduce.py"
    if python -m pytest -q -c source/pyproject.toml "$suite/test_correlation.py" \
        "$suite/test_mstats_basic.py" "$suite/test_marray.py" -k integer_coordinate_intercept
    then
        test "$root" = combined
    else
        status=$?
        test "$status" = 1 && test "$root" != combined || exit 1
    fi
done
export PYTHONPATH="$work/combined"
suite="$PYTHONPATH/scipy/stats/tests"
python "$review/verify.py"
python "$review/../verify.py"
python "$review/evidence/midpoints.py"
python -m pytest -q -c source/pyproject.toml "$suite/test_correlation.py" "$suite/test_mstats_basic.py"
python -m pytest -q -c source/pyproject.toml "$suite/test_marray.py" -k 'slopes_intercepts or integer_coordinate_intercept'
python -m pytest -q -c source/pyproject.toml "$suite/test_axis_nan_policy.py"
for root in slope-draft combined; do
    PYTHONPATH="$work/$root" python "$review/evidence/benchmark.py"
done
```

The grid script prints every method's mismatch count and the three-point counterexample. Eight mismatches remain on the combined prototype. For comparison, rerun it with `PYTHONPATH="$work/upstream"`.
