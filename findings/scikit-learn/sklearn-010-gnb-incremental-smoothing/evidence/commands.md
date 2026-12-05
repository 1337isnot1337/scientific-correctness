# Verification commands

Use scikit-learn at `cd3a99f59da7d2b328ecd80b2de4b1acb0062103`. The recorded run used the pinned checkout's Python files over identical copies of the scientific Python development wheel on both sides. The baseline includes the test hunk, and the patched copy applies the implementation hunk too. [Source verification](source-check.txt)

Run the affected test module in each environment with Array API enabled for SciPy.

```sh
SCIPY_ARRAY_API=1 python -m pytest -q sklearn/tests/test_naive_bayes.py
```

From this report directory, use the corresponding environment for each standalone run.

```sh
SCIPY_ARRAY_API=1 python reproduce.py
SCIPY_ARRAY_API=1 python check_reference.py
```

The reference checker also requires Array API Strict. It uses only the patched environment. The separate estimator check calls `sklearn.utils.estimator_checks.check_estimator(GaussianNB(), on_fail=None, on_skip=None)` in each environment and compares the returned check statuses.
