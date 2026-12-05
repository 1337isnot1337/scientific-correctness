# Verification commands

Build the pinned source with a supported CPython. The recorded run used CPython 3.14.6, GCC, and the Git submodule revisions in the source receipt.

```sh
git checkout --detach c8fa8d8b9a58d4286e5d6d8865da6011c46d45cf
git submodule update --init
uv build --wheel --python python3.14
```

Install the wheel and test requirements in an isolated environment. From the report directory, run `python reproduce.py` with that environment. For tests, the baseline environment uses the built package with the test hunk applied. The second environment applies the implementation hunk to an otherwise identical installation. From outside the source checkout, point pytest at the installed files as follows.

```sh
python -m pytest -q "$NUMPY_INSTALL/numpy/lib/tests/test_nanfunctions.py"
python -m pytest -q "$NUMPY_INSTALL/numpy/lib/tests/test_nanfunctions.py" \
    "$NUMPY_INSTALL/numpy/_core/tests/test_numeric.py"
```

The first invocation is the recorded baseline command. The second invocation includes the neighboring numeric suite on the patched package. With that package loaded, `python check_reference.py` checks cases against exact rational arithmetic.
