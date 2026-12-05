# Replay the comparisons

The example and supplemental checks use Python, NumPy and SciPy. Install the tested release in an isolated Python 3.14 environment and run from the finding directory.

```sh
python -m pip install "numpy==2.5.5" "scipy==1.18.1"
python reproduce.py
python check_reference.py
python evidence/independent_reference.py
```

The supplementary script exits with status 1 when a comparison fails. The independent review script prints each discrepancy. [Source and wheel digests](source-check.txt)

## Development and patch tests

Set `CASE` to the absolute path of this finding. Use an isolated SciPy source checkout of `6f9fede65849b39db0dc2526a640e44b2fa08e2c` and its development test dependencies. Build and install that checkout, then run the three scripts above with that installation. See the [SciPy build instructions](https://docs.scipy.org/doc/scipy/building/index.html).

Apply only the tests to clean source first.

```sh
git apply --include=scipy/stats/tests/test_discrete_distns.py "$CASE/fix.patch"
```

Reinstall the updated tests if running against an installed copy. From outside the source directory, run the following focused comparison.

```sh
python -m pytest -q -p no:cacheprovider --disable-warnings --pyargs scipy.stats.tests.test_discrete_distns -k 'binom_moments_near_one or bernoulli_standardized or binom_point_mass or binom_skewness_near_half or bernoulli_raw_moments or bernoulli_instance_badvalue'
```

Apply the implementation hunk in the same checkout and refresh that installation.

```sh
git apply --include=scipy/stats/_discrete_distns.py "$CASE/fix.patch"
```

Repeat the focused comparison and run both neighboring test modules, the reproducer and the reference scripts.

```sh
python -m pytest -q -p no:cacheprovider --disable-warnings --pyargs scipy.stats.tests.test_discrete_distns scipy.stats.tests.test_discrete_basic
```

For the recorded runs, the release wheel was extracted directly and the native development installation was copied to isolated directories. The commands used the test files in each corresponding installation. A further run applied both SCIPY-021 and SCIPY-022 to the same pinned source and passed all 518 tests in the two modules.
