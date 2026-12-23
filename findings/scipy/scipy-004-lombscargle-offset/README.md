# SciPy floating-mean Lomb–Scargle loses power accuracy with a large measurement offset

Verified against SciPy main `00e6b06ab98949389a49db878fcd36815878455d`
on 2026-12-04 UTC. The local compiled runtime identifies itself as
`2.0.0.dev0+git20261203.80a1a3e`. The signal implementation matched the
current checkout byte for byte, and the source diff between the pins
contained no changes under `scipy/signal`. The regression tests ran from
the current checkout's test file copied into that runtime.
[Verified follow-up commit](https://github.com/scipy/scipy/commit/40960087786198b6a7a35612ab3857e32d64598f) contains no signal-source changes from the tested pin, and the patch applies there.
[Pinned implementation](https://github.com/scipy/scipy/blob/00e6b06ab98949389a49db878fcd36815878455d/scipy/signal/_spectral_py.py#L247-L328)

## Reproduction

Run in this finding’s directory with the recorded unpatched package installed.

```sh
python reproduce.py
```

The nine measurements are small integers. Adding the offsets in the table
preserves the sample differences exactly in binary64. With
`floating_mean=True`, the reference compares the residual sum of squares
of a direct least-squares fit of cosine, sine, and intercept to that of the
constant-only fit. The intercept absorbs a constant measurement shift. This
is the normalized power in equation (4) of Zechmeister and Kürster.
[Zechmeister and Kürster, 2009](https://www.aanda.org/articles/aa/pdf/2009/11/aa11296-08.pdf) · [Baseline output](evidence/baseline-output.txt) · [Patched output](evidence/patched-output.txt)

| Added offset | Current main, 0.5 rad per time unit | Least-squares reference | Patched |
| --- | ---: | ---: | ---: |
| `0` | `0.2602111375` | `0.2602111375` | `0.2602111375` |
| `1e9` | `-0.0004642988` | `0.2602111375` | `0.2602111375` |
| `1e12` | `inf` | `0.2602111375` | `0.2602111375` |
| `-1e12` | `8.77354e-10` | `0.2602111375` | `0.2602111375` |

## Cause and patch

The floating-mean algorithm obtains weighted covariances and variance by
subtracting raw moments. A large common offset makes the two terms of
`E[y²] - E[y]²` nearly equal, so the normalization denominator can become
negative, zero, or orders of magnitude too large. The cosine and sine
cross-moments also lose precision.

The patch shifts the observations by an approximate weighted mean before
calculating any moments and bounds the shift using the range of observations
with positive weight. The intercept absorbs this shift exactly in real
arithmetic. The tests include positive and negative offsets plus a retained
outlier with zero or very small weight. All nine regression cases failed
before the patch. Afterward, all 24 Lomb–Scargle tests and all 138 spectral
tests passed. The power and amplitude controls also matched a direct fit.
[Patch](fix.patch) · [Baseline test failures](evidence/baseline-tests.txt) · [Lomb–Scargle tests](evidence/targeted-tests.txt) · [Spectral tests](evidence/spectral-tests.txt) · [Power and amplitude controls](evidence/controls.txt)

## Upstream status

PR #21277 introduced the floating-mean algorithm and tests with a modest
offset. In PR #21729, an earlier negative-power problem arose at certain
frequencies from ill-conditioned sine and cosine moments. Its fix bounds
those denominators. The open complex-input PR #26725 still calculates the
variance by subtracting raw moments. The applicable release notes and
targeted GitHub and web searches yielded no matching report about loss of
normalized power due to a large additive offset in the measurements.
Everything here remains local.
[PR #21277](https://github.com/scipy/scipy/pull/21277) · [PR #21729 discussion](https://github.com/scipy/scipy/pull/21729#issuecomment-2438428491) · [PR #26725 diff](https://github.com/scipy/scipy/pull/26725/files) · [SciPy 1.15 release notes](https://docs.scipy.org/doc/scipy-1.15.0/release/1.15.0-notes.html) · [Search results](evidence/prior-art.txt)

## Update, December 23, 2026

SciPy has since moved `lombscargle` to the array API, and [the draft](fix.patch) calls NumPy directly. The [rebased patch](rebased-2026-12-23.patch) for main `ec6d71e11` makes the same shift with array API functions. All nine tests fail on main and pass with it, along with the 20 existing Lomb–Scargle tests. In a separate check against an exact weighted least-squares fit, offsets from 1e8 to 1e14 gave a wrong power in 298 of 298 cases before the patch and in none after it. [Review record](../../../archive/review-2026-12-23/README.md#audited-records-on-december-23) · [Output](../../../archive/review-2026-12-23/output/scipy-004.txt)

[Review SCIPY-004](https://github.com/1337isnot1337/scientific-correctness/issues/27) · [Default-branch comparison](../../../prior-art/default-branches.md#scipy-004)
