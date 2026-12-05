## Independent patch review

I independently applied the patch to SciPy commit `79534f609a31941fc6076542cf0916400f4ac44d` and tested it using a clean native installation on Linux x86-64, CPython 3.14.10 and NumPy 2.5.5. The reviewed patch has SHA-256 `74ba7b334c541d94ef765c370805eb9b117151a3461dd0b2e17748a6c0df34a6`. All four new NumPy regressions failed with the original implementation. The patched implementation passed all 39 MAD and IQR tests in `test_stats.py`.

My reference orders the original integers, averages the two central values as Python fractions, and finds the median of the resulting exact absolute differences. The NumPy sweep includes 600 samples with signed and unsigned 32- and 64-bit integers, native and swapped byte order, odd and even lengths, opposite extrema and tightly clustered values with far outliers. The original implementation missed 222 cases. All 600 passed after the patch. I also tested axis selection, retained dimensions, scale arrays, Gaussian normalization, explicit median centering, a coordinate-sensitive custom callable, omission of floating NaNs and empty inputs.

Each of NumPy, Array API Strict 2.6.1, JAX 0.12.1 in 64-bit mode and PyTorch 2.15.0+cpu passed 28 additional dtype and endpoint cases. Six empty or scalar reductions succeeded per backend. JAX compiled the integer calculation and matched the exact result with 64-bit mode enabled and disabled. MArray 0.0.12 over NumPy passed eight masked reductions including all-masked rows, partially masked rows with few observations and valid data at the largest integer. With MArray over Array API Strict or PyTorch, three partially masked integer dtypes also gave the correct value. MArray over JAX attempted an in-place assignment on an immutable JAX array in both the baseline and patched runs. These are CPU results.

On this host a 200,000-element int64 vector with a small common origin took 5.38 ms before the patch and 7.88 ms afterward. With a large common origin it took 4.70 ms and 6.87 ms respectively. The original implementation gave incorrect values for the large-origin examples in the numerical checks. The timing inputs were uniformly sampled integers from 0 through 999, with offsets 0 and 2**60. The benchmark script records the sample sizes and repetition counts.

Run the following with the patched SciPy installed. Set the Array API environment variable before importing SciPy. Each backend command uses the corresponding installed backend. The MArray command uses NumPy as its underlying namespace.

```sh
python check.py
SCIPY_ARRAY_API=1 python backends.py strict
SCIPY_ARRAY_API=1 JAX_ENABLE_X64=1 python backends.py jax
SCIPY_ARRAY_API=1 python backends.py torch
SCIPY_ARRAY_API=1 python backends.py marray
SCIPY_ARRAY_API=1 JAX_ENABLE_X64=0 python edge.py jax
python -m pytest -q scipy/stats/tests/test_stats.py -k 'TestMedianAbsDeviation or TestIQR'
```

I recommend marking the patch reviewed for the tested CPU backends.

Run the independent reviewer scripts from the [patch review directory](patch-review/). [600-sample output](patch-review/final-main.txt) · [JAX in 32-bit mode](patch-review/final-edge-jax32.txt) · [Masked JAX baseline](patch-review/masked-jax-clean.txt) · [Masked JAX with the patch](patch-review/masked-jax-install.txt)
