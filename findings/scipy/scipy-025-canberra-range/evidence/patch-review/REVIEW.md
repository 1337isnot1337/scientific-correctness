# Independent review of SciPy Canberra distances

**The revised patch corrects the demonstrated per-coordinate errors for real-valued inputs. Summation near the overflow threshold remains approximate.** Case [94](https://github.com/1337isnot1337/scientific-correctness/issues/94) was reviewed at SciPy commit `79534f609a31941fc6076542cf0916400f4ac44d`. I independently applied patch SHA-256 `b24e023538c4be3600914db9798ea81e5378ef09d16f8ad2cd58906dd198d89e` and rebuilt both native extensions. The test environment used CPython 3.14 on Linux x86-64 and NumPy 2.5.5.

## Tests and numerical results

- All 906 passing tests and 7 skips in the patched upstream distance module are recorded in `v2-suite.txt`. NumPy and Array API Strict together passed all 55 selected Canberra tests. With only the new tests applied to the clean source, five failed and one passed. The passing test protects a previously correct native weighted sum that the first draft broke.
- `check.py` converts each binary64 input and weight to an exact Python `Fraction`, sums the exact terms, and rounds to binary64. All 3,588 seeded one-coordinate cases agreed within two ULPs in each of three calls (unweighted, reversed and weighted). Inputs include adjacent numbers, signed zeros, maximum values, subnormals, opposite signs and extreme weights. All 735 outputs from the named, callable and reference-string paths of `pdist` and `cdist` agreed within one ULP. The script also verifies output buffers and noncontiguous input.
- `edge.py` passed 336 native long-double scalar and optimized pairwise comparisons with exact fractions. This platform provides a 64-bit significand. The legacy C wrappers passed all 25 tested entries. The scalar calculation emitted no default warnings on mixed very large and very small finite inputs.
- `backend.py` passed 20 float32/float64 outputs each on NumPy, Array API Strict, CPU PyTorch and CPU JAX. The JIT-compiled JAX calls also passed. `compatibility.py` produced identical baseline and candidate logs for ordinary complex data, output dtypes, NaNs, infinities, negative/NaN/infinite weights, empty inputs and signed zeros.
- The scalar and native paths exploit the invariance of each ratio under common scaling. Near the largest magnitude, halving both real operands keeps the difference and sum in range. The native weighted path keeps the original multiplication order when its product is normal. Otherwise, it computes the ratio first.

## Weighted sum at the overflow threshold

`rounding_search.py` evaluated **17,578 two-coordinate cases through both compiled public pairwise APIs**. Each reference uses exact fractions. The first candidate changed 36 correctly finite baseline results to infinity, including 20 where the true sum was within the representable range. No such transition occurred in the revised candidate. In addition, 3,061 previously infinite outputs became correctly finite.

The sweep also found 205 exact sums that round to infinity but return finite after the patch. The old intermediate `weight * abs(x-y)` overflowed in all 205. Once that false per-coordinate overflow is removed, rounding the individual terms can underestimate their sum. In this sweep those true sums exceeded the largest finite value by at most 1.813 spacings at that value. Other boundary effects occurred on both baseline and candidate. For `u=[3, nextafter(3, 4)]`, `v=[1, 1]`, and both weights equal to the largest binary64 value, the exact total rounds to that finite value. Both implementations give infinity. See `actual-rounding-clean.txt`, `actual-rounding-v1.txt`, `actual-rounding-v2.txt` and `sum_boundary.py`.

## Compatibility, timing and scope

The scalar API accepts complex coordinates. `complex_limits.py` records two existing errors outside the real-coordinate correction. For opposite coordinates with both components equal to the smallest binary64 subnormal, SciPy gives 1.5 and the exact distance is 1. For coordinates `(M, 0)` and `(M, 1)` with real weight `M` equal to the largest finite binary64 number, SciPy gives zero and the correctly rounded distance is 0.5. Both examples reproduce with and without the patch. Named pairwise calls reject complex arrays. The callable and reference-string paths cast complex input coordinates to binary64.

CPU JAX flushes an intermediate subnormal in a separate example. `jax_subnormal.py` shows that JAX itself computes `tiny/3` as zero, and both SciPy versions give the same result.

In two interleaved, single-core CPU-time measurements (each the median of 11 calls), ordinary 768-by-32 unweighted `pdist` took 8.4–8.8 ms on baseline and 16.9–17.5 ms patched. Weighted `pdist` took 9.0–9.3 ms and 24.3–26.4 ms. A 128-by-512 batched scalar call took 0.328–0.335 ms and 0.404–0.417 ms. Inputs and measurements are in `bench.py` and `v2-cpu-timing.txt`.

## Replay

The [commands](../commands.md) describe how to build the pinned sources and rerun the checks. [Exact-reference comparisons](v2-results.txt) · [Strict Array API tests](v2-strict-suite.txt) · [Independent full suite](v2-suite.txt)
