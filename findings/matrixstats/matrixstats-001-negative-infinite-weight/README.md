# matrixStats weighted median mishandles infinite weights

On current development source, `matrixStats::weightedMedian` can give a negative infinite weight the same influence as a positive infinite weight. It can also discard all usable finite-weight observations when an omitted observation holds the only positive infinite weight.

## Reproduction and reference

Run [reproduce.R](reproduce.R) with `Rscript` and the development build installed. The documentation treats negative weights as zero, retains only equally weighted positive infinities when any remain, and drops missing observations before calculation with `na.rm = TRUE`. Base R's `median` gives the reference for all three cases because the retained observations have equal weights. [Pinned weighted median documentation](https://github.com/HenrikBengtsson/matrixStats/blob/197c138c2d041ef2f1694e4fcc2188d1f30eada9/man/weightedMedian.Rd)

| Values | Weights | Actual | Expected |
| --- | --- | ---: | ---: |
| `c(10, 20, 100)` | `c(Inf, Inf, -Inf)` | `20` | `median(c(10, 20)) = 15` |
| `c(10, 20, 100)` | `c(-Inf, Inf, Inf)` | `20` | `median(c(20, 100)) = 60` |
| `c(NA, 10, 30)`, `na.rm = TRUE` | `c(Inf, 1, 1)` | `NA` | `median(c(10, 30)) = 20` |

## Root cause and patch

On encountering a positive infinite weight, the native implementation starts over and assigns unit weight to every value whose weight satisfies `isinf()`. That predicate also includes `-Inf`. The implementation also starts this pass before checking whether the triggering observation is missing. The patch starts the pass only if the observation is eligible and assigns weight only for `R_PosInf`. The regression exercises both integer and double input and checks the missing observation with `na.rm` set to `TRUE` and `FALSE`. [Patch](fix.patch)

## Current development validation

Reproduced on native builds of matrixStats `1.5.0-9000` from the current upstream default branch with R `4.6.2`. The unpatched build failed the new regression. The patched reproduction matched all three reference values. Four patched package scripts passed, covering the vector and row entry points with and without subsets. [Pinned development revision](https://github.com/HenrikBengtsson/matrixStats/commit/197c138c2d041ef2f1694e4fcc2188d1f30eada9) · [Current development output](evidence/development.txt) · [Patched output](evidence/patched.txt) · [Before tests](evidence/before-tests.txt) · [Vector tests](evidence/weightedMedian.R.after.txt) · [Vector subset tests](evidence/weightedMedian_subset.R.after.txt) · [Row tests](evidence/rowWeightedMedians.R.after.txt) · [Row subset tests](evidence/rowWeightedMedians_subset.R.after.txt)

## Prior reports and attempted fixes

Public issue and pull request searches combined `weightedMedian` with `Inf`, negative or infinite weights, and `na.rm` or missing values. Project NEWS records an earlier correction to make row and column helpers handle infinite weights like `weightedMedian`. PR #52 corrected the separate singleton shortcut for a missing **weight**. The tracker, changelog, and current source review found no public report or patch matching either trigger above. [Tracker search](https://github.com/HenrikBengtsson/matrixStats/issues?q=is%3Aissue+weightedMedian+Inf) · [Pinned NEWS](https://github.com/HenrikBengtsson/matrixStats/blob/197c138c2d041ef2f1694e4fcc2188d1f30eada9/NEWS) · [PR #52](https://github.com/HenrikBengtsson/matrixStats/pull/52)

[Review MATRIXSTATS-001](https://github.com/1337isnot1337/scientific-correctness/issues?q=is%3Aissue+MATRIXSTATS-001+in%3Atitle) · [Default-branch comparison](../../../prior-art/default-branches.md#matrixstats-001)
