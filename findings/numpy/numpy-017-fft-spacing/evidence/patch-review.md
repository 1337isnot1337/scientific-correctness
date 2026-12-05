## Independent patch review

Reviewed December 5, 2026 UTC on native Linux x86-64 with NumPy development commit `c8fa8d8b9a58d4286e5d6d8865da6011c46d45cf` and CPython 3.14.10. I extracted both modified files from that commit, independently applied the final patch with SHA-256 `63853d9f0012e09b56fffe07f18fdcccc1fbec365ed19e54aea1f720f6512099`, and installed the resulting source and tests into a clean native build. The new tests produced 4 failures and 1 pass on the original implementation. All 275 FFT tests passed with the patch.

For a bin with signed integer index `k`, its exact frequency is `k/(n*d)`. I computed the reference using Python rational arithmetic on the exact represented input. The grid checks cover narrow spacing dtypes and a range of sample lengths. The one-sided API also covers all four unsigned NumPy length widths. Additional controls exercise NumPy and Python zero-spacing behavior, infinities, NaN, complex dtypes, extended precision, broadcast masks, and the reciprocal-time units produced with Astropy 8.0.3 and Pint 0.26.2. Signed index construction for the two-sided API is tracked separately in registry issue #91.

The initial patch fixed the reported integer overflow. I found a regression from rounding `k/n` before dividing by a tiny spacing. For `n=230`, `k=61`, and `d=float.fromhex("0x0.10f9525d7ee31p-1022")`, the exact result rounds to binary64's largest finite number. The new operation order initially returned infinity. A second regression test uses native extended precision, where 63 fraction bits are available on this host. At a boundary between a finite value and infinity, a small relative-error tolerance cannot substitute for a finiteness check.

The signed binary64 boundary sweep uses rational reference values and also checks finite answers to within two units in the last place. The long-double sweep compares exact rational bin indices against the rounding midpoint above the largest finite value in the platform format.

The final patch passed all 224 rational grid comparisons, all 8,256 signed binary64 checks and all 4,143 native long-double threshold checks. The largest error among the finite binary64 boundary results was one unit in the last place. All ten custom-scalar and array dispatch cases preserved baseline behavior. I exercised the extended-format-dependent regression’s skip path by temporarily using binary64 as a stand-in for long double. The test runner received the expected skip exception. I did not execute on a separate equal-precision platform. For reproducibility on this host, run the following with the patched NumPy, plus Astropy and Pint for the unit test.

```sh
python check.py
python boundary.py
python wide-boundary.py
python units.py
python dispatch.py
python skip.py
python -m pytest -q numpy/fft/tests
```

In one local timing, `rfftfreq(65536)` took 135 microseconds before and 141 after. The near-maximum and smallest positive float64 spacings took 670 and 494 microseconds in the patch, compared with approximately 139 microseconds for their incorrect baseline grids. Timings are specific to this host. The complex and general array-like spacing inputs received compatibility checks. The extreme overflow-cutoff checks exercised scalar real spacings. I recommend marking the patch reviewed within that scope.
