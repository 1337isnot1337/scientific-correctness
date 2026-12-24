# Astropy splits simultaneous observations across a shared bin edge

Reproduced on Astropy's current default branch [7957d101088c](https://github.com/astropy/astropy/commit/7957d101088c623e6dc6e5d64c698176b211b2b2), checked December 3, 2026 (America/Chicago). The official development wheel was Astropy 9.0.0.dev54+g7957d1010. Its downsampling module matched the checked-out source byte for byte. [Source verification](evidence/source-check.txt)

## Reproduction

Run `python reproduce.py`. Two observations, with fluxes 1 and 3, have the same timestamp one second after the origin. The requested bins span seconds 0–1 and 1–2. The implementation specifies that a timestamp shared by two adjacent bins belongs to the bin that starts at that timestamp. Both observations therefore belong in the second bin and the mean is `(1 + 3) / 2 = 2`.

| Bins | Expected | Current main | Patched |
| --- | --- | --- | --- |
| Fixed width | `[masked, 2.0]` | `[1.0, 3.0]` | `[masked, 2.0]` |
| Explicit starts and ends | `[masked, 2.0]` | `[1.0, 3.0]` | `[masked, 2.0]` |

[Standalone reproduction](reproduce.py) · [Current output](evidence/repro-head.txt) · [Patched output](evidence/repro-patched.txt)

## Cause and patch

The bin-end search first assigns all observations at a shared edge to the preceding bin. An adjustment then moves one observation at each start. With duplicate timestamps the remaining observations stay in the preceding bin. [Current code](https://github.com/astropy/astropy/blob/7957d101088c623e6dc6e5d64c698176b211b2b2/astropy/timeseries/downsample.py#L287-L314)

[fix.patch](fix.patch) assigns observations to the latest eligible bin start for nonoverlapping bins, after the existing code removes observations outside the bins or in gaps. The existing bin-end rule still applies when bins overlap. Both new cases failed on current main. All 38 downsampling tests passed with the patch. The full time-series suite recorded 2,875 passes and 6 skips. [Regression failures](evidence/test-head.txt) · [Patched tests](evidence/test-patched.txt) · [Time-series suite](evidence/test-timeseries-patched.txt)

## Upstream status

Searches covered open and closed issues, PRs, indexed comments, public web results, and the current changelog. The closest discussion, in PR #12527, identified a related indexing problem when several bin starts mapped to one observation. That PR fixed custom-bin arguments and out-of-range cases. No report or fix for several observations at one shared edge turned up in the searches. [Search record](evidence/upstream-check.txt) · [PR #12527 discussion](https://github.com/astropy/astropy/pull/12527#issuecomment-984019182)

## Registry review

An independent review on December 23, 2026 confirmed the finding. [Review record](../../../archive/review-2026-12-23/README.md) · [Review #49](https://github.com/1337isnot1337/scientific-correctness/issues/49)
