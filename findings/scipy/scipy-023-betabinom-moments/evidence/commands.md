# Reproducing the results

For the released version, use Python 3.14 with the tested dependencies. Run from the finding directory.

```sh
python -m pip install "numpy==2.5.5" "scipy==1.18.1"
python reproduce.py
python evidence/urn_reference.py
```

The urn reference prints a verdict for each of the four moment values. To replay the development case, check out SciPy commit `79534f609a31941fc6076542cf0916400f4ac44d`, install its test dependencies, and build in an isolated environment. Run the same two scripts against that installation. [SciPy build instructions](https://docs.scipy.org/doc/scipy/building/index.html) · [Source and wheel digests](source-check.txt)

In the checkout, set `CASE` to the absolute path to this finding. Apply the new tests on their own.

```sh
git apply --include=scipy/stats/tests/test_discrete_distns.py "$CASE/fix.patch"
```

Refresh the installed tests, then run this command from outside the SciPy source directory.

```sh
python -m pytest -q --disable-warnings -p no:cacheprovider --pyargs scipy.stats.tests.test_discrete_distns -k betabinom_moments
```

Apply the implementation portion and refresh the installation.

```sh
git apply --include=scipy/stats/_discrete_distns.py "$CASE/fix.patch"
```

Repeat the focused test, run the two neighboring modules, and rerun the reference scripts in the finding directory.

```sh
python -m pytest -q --disable-warnings -p no:cacheprovider --pyargs scipy.stats.tests.test_discrete_distns scipy.stats.tests.test_discrete_basic
python reproduce.py
python check_api.py
python evidence/urn_reference.py
python evidence/check.py
python evidence/boundaries.py
python evidence/prove.py
```

The recorded runs used the official extracted wheel and isolated installations with all 794 tracked Python files verified against this commit and native binaries from `6f9fede65849`. Each installed file changed by the patch matched a fresh application to the pinned source. The test-only run used the pristine implementation and the proposed tests. The timing script uses the same two development environments. [Benchmark script](timing.py) · [Timings](timing.txt) · [Broadcast checks](api-patched.txt)
