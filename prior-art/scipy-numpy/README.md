# Prior art for the SciPy and NumPy findings

I refreshed both upstream default branches on December 3, 2026
US Central time and reproduced each issue using the unpatched source
from the exact commit in a locally built development package.

| Project and current main | Actual | Reference |
| --- | ---: | ---: |
| SciPy `80a1a3efe377e0f0e68d247353b0cb80f49e3c0f` | p = 0.02631042986 | p = 0.48392867056 |
| NumPy `f14ff1a5b61f361633abe7e708e28dd055837b70` | SD = 5.65685424949 | SD = 4 |

[SciPy run](scipy-latest-main.txt) · [NumPy run](numpy-latest-main.txt)

## SciPy logrank risk-set variance

**Exact prior report.** On October 19, 2026, CHECKUPAUTO publicly
reproduced this overflow in `scipy.stats.logrank` in a scirust PR
that fixed the equivalent Rust calculation. The PR gives the same
hypergeometric variance formula and a two-cohort reproduction with
140,000 subjects. I ran its example on current SciPy main and got
chi-square 12,330.8204599787 against the reference 2,857.122448979592.
The local SciPy patch gives 2,857.122448979593. This establishes an
earlier public report of the SciPy defect and a fix in scirust.
[scirust PR #1644](https://github.com/Memorithm/scirust/pull/1644) · [Replay script](scipy-scirust-replay.py) · [Replay output](scipy-scirust-replay.txt)

**SciPy status.** The integer products appear in the March 30, 2023
merge that introduced the test. Git blame attributes both current
products to that merge. I found no SciPy issue or PR addressing them
after checking the original review, the `ecdf` risk-count change,
the later documentation correction, and Array API tracking.
[Original PR](https://github.com/scipy/scipy/pull/18196) · [Introduction commit](https://github.com/scipy/scipy/commit/14c13cfe0a4670919a74c6f96203f1fd3f4f1f9b) · [Current code](https://github.com/scipy/scipy/blob/80a1a3efe377e0f0e68d247353b0cb80f49e3c0f/scipy/stats/_survival.py#L655-L674) · [Blame](scipy-blame.jsonl) · [Risk-count PR](https://github.com/scipy/scipy/pull/18187) · [Documentation PR](https://github.com/scipy/scipy/pull/19950) · [Array API tracking](https://github.com/scipy/scipy/issues/26936)

**Related precedent.** SciPy previously fixed a `kendalltau` bug
where products of large tie counts overflowed and changed the
asymptotic p-value. The fix converts those counts to
Python integers. A separate `kruskal` report also documented sample-count
overflow. As a precedent for the logrank calculation itself, R's
`survival::survdiff` already performed the risk-set variance products
in double precision in its 2022 source. [Kendall report](https://github.com/scipy/scipy/issues/18139) · [Kendall fix](https://github.com/scipy/scipy/pull/18193) · [Kruskal report](https://github.com/scipy/scipy/issues/7759) · [R survival source](https://github.com/therneau/survival/blob/f670e029c56989d39845214fd7cd2b1c3f84295e/src/survdiff2.c#L58-L83)

## NumPy masked standard deviation

**Finding.** There is public prior discussion of the underlying
argument-handling concern. During the original feature review on
July 5, 2023, a reviewer flagged that a proposed top-level
`numpy.var` wrapper could silently discard a supplied mean for
subclasses, with `MaskedArray` specifically discussed. The author
then recorded that masked-array support had been added. The
July 7 merge added `mean` to `MaskedArray.std` and kept the existing
call to `self.var` without it. It also added actual use of the
argument to `MaskedArray.var`. The same signature and call remain
on current main. I found no issue, review comment, or patch that
separately identifies or fixes the omission inside the merged
`MaskedArray.std` method. [Reviewer comment](https://github.com/numpy/numpy/pull/24126#discussion_r1253732362) · [Support update](https://github.com/numpy/numpy/pull/24126#issuecomment-1623406943) · [Merge commit](https://github.com/numpy/numpy/commit/ab2178b47c0ee834180c318db196976623710691) · [Current code](https://github.com/numpy/numpy/blob/f14ff1a5b61f361633abe7e708e28dd055837b70/numpy/ma/core.py#L5613-L5634) · [Blame](numpy-blame.jsonl)

**Other nearby reports.** NumPy #27677 covers a documentation mismatch
for the availability of `mean` in 1.26.4. NumPy #12461 and PR #33399
cover NaN slices. Issue #21023 and PR #21814 concern result dtype and
the `dtype` argument. I checked the patches for the latter two
PRs for a forwarding change. [Version documentation issue](https://github.com/numpy/numpy/issues/27677) · [NaN report](https://github.com/numpy/numpy/issues/12461) · [NaN patch](https://github.com/numpy/numpy/pull/33399) · [Dtype report](https://github.com/numpy/numpy/issues/21023) · [Dtype patch](https://github.com/numpy/numpy/pull/21814)

## Search coverage

I queried GitHub issues, pull requests, commits and Discussions,
including exact function names, variable names, alternate spellings,
and symptoms. I read the relevant PR review comments and diffs,
checked file history and blame, and searched release documentation.
Public web searches also included Scientific Python discussions,
mailing-list archives, Stack Overflow, and Cross Validated. The
results support a bounded conclusion about the public sources checked.
[Default branch verification](default-branches.tsv) · [Cross-repository queries](cross-repository-search.txt) · [SciPy GitHub queries](scipy-search.jsonl) · [NumPy GitHub queries](numpy-search.jsonl) · [Additional NumPy cross-repository queries](numpy-cross-repository-fine.txt) · [GitHub Discussions](github-discussions.txt) · [SciPy file history](scipy-survival-history.tsv) · [NumPy file history](numpy-ma-history.tsv) · [Query script](search-github.sh)
