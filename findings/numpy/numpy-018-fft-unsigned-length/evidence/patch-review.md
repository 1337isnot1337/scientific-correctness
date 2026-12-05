## Independent patch review

Reviewed December 5, 2026 UTC on native Linux x86-64 with CPython 3.14.10 and NumPy development commit `c8fa8d8b9a58d4286e5d6d8865da6011c46d45cf`. I extracted the two affected files from the pinned commit, applied patch SHA-256 `5130cee40f809c897ddcd812889550cdff75a99c0adfce3721f6c57f41c1ca21` independently, and copied the resulting files into a clean native installation. All eight regression cases failed on the original implementation. The patched implementation passed all 278 NumPy FFT tests.

For output index `k`, the signed bin in the documented order is `(k + n//2) % n - n//2`. Evaluating that expression with Python integers and dividing by the exact rational sample-window duration supplied independent reference values. Across 291 grids, the patch handled all four signed and unsigned NumPy integer widths, Python integer lengths, odd and even windows, the singleton, and positive and negative sample spacing. All four unsigned widths also assigned the expected negative frequency to a synthetic Fourier peak at index 6 of a nine-sample signal. These tests emitted no warnings.

Run `python grid_check.py` in the patched environment. Run `python -m pytest -q numpy/fft/tests` on the patched NumPy checkout. I recommend marking this patch reviewed for the tested CPU backend.

[Grid comparison](grid_check.py) · [Captured output](grid-checks.txt)
