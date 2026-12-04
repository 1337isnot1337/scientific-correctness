# Replaying the comparison

Start with a clean checkout of pandas at commit `92363de4d8c16b5c0edd5736ef2ea5e1728de423` and a development build in an isolated environment with the pandas test dependencies. Set `case_dir` to the absolute path of this finding in the registry. From the pandas checkout, verify the imported build, capture the public predictions and add just the regression tests.

```sh
python -c 'import pandas as pd; print(pd.__version__, pd.__git_version__)'
python "$case_dir/reproduce.py"
git apply --check "$case_dir/fix.patch"
git apply --include=pandas/tests/series/methods/test_interpolate.py "$case_dir/fix.patch"
python -m pytest -q pandas/tests/series/methods/test_interpolate.py pandas/tests/frame/methods/test_interpolate.py
```

Three cases fail. The first compares the unexpected positive result with zero. The other two raise an overflow warning that the pandas test configuration treats as an error. The public reproducer captures each warning and prints the returned value. [Baseline test output](baseline-tests.txt) · [Baseline predictions](baseline-output.txt)

Apply the remaining hunk to the same development checkout and run the comparison again.

```sh
git apply --exclude=pandas/tests/series/methods/test_interpolate.py "$case_dir/fix.patch"
python -m pytest -q pandas/tests/series/methods/test_interpolate.py pandas/tests/frame/methods/test_interpolate.py
python "$case_dir/reproduce.py"
python "$case_dir/verify-controls.py"
```

For the recorded runs, the baseline and patched environments used separate copies of the same Meson-built installation. Both received the regression tests. The patched copy also received the changed implementation. A fresh checkout and patch application reproduced both tested files byte for byte. [Patched test output](patched-tests.txt) · [Patched predictions](patched-output.txt) · [Exact-reference controls](controls.txt)
