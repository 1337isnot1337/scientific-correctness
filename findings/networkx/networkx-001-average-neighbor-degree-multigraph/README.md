# NetworkX average neighbor degree undercounts parallel edges

For multigraphs, `networkx.average_neighbor_degree` counts every parallel edge in the divisor but counts each distinct neighboring node only once in the numerator. With a named weight attribute it also overlooks the actual edge weights. The result can be less than every contributing neighbor's degree, even when all edge weights are positive.

## Reproduction and reference

Run [reproduce.py](reproduce.py) with the NetworkX development build installed. Node 0 has two edges to node 1 and one to node 2. The target degrees are `2` and `1`. Treating each edge as one observation gives `(2 + 2 + 1) / 3 = 5/3`. Assigning edge weights `4`, `1`, and `2` gives `(4 × 2 + 1 × 2 + 2 × 1) / (4 + 1 + 2) = 12/7`. In the directed example the edges point away from node 0, and the target degree is the in-degree. [Pinned API source and weighted-average definition](https://github.com/networkx/networkx/blob/ca5b71c1ae9cc146dc0f16b3e796769da6502f06/networkx/algorithms/assortativity/neighbor_degree.py)

| Graphs | Weight argument | Actual | Expected |
| --- | --- | ---: | ---: |
| `MultiGraph` and `MultiDiGraph` | `None` | `1.0` | `5/3` |
| `MultiGraph` and `MultiDiGraph` | `'weight'` | `0.42857142857142855` | `12/7` |

## Root cause and patch

The multigraph adjacency maps each neighbor to a dictionary of edge keys and their attributes. The implementation treats that dictionary as the attributes of a single edge. The patch uses its length for unit weights and sums the individual edge weights when a weight attribute is specified. Both versions use the source degree or strength as the divisor. The regression tests directed and undirected parallel edges on loop-free graphs, including a missing edge weight that defaults to one. [Patch](fix.patch)

## Current development validation

Reproduced in an isolated editable install of NetworkX `3.7.1rc0.dev0` at the current upstream `main` revision. All four regression cases failed on the unpatched implementation. The patched assortativity test suite had 50 passes and one skip. Ruff and the Git whitespace check passed. [Pinned development revision](https://github.com/networkx/networkx/commit/ca5b71c1ae9cc146dc0f16b3e796769da6502f06) · [Current development output](evidence/development.txt) · [Patched output](evidence/patched.txt) · [Before tests](evidence/before-tests.txt) · [After tests](evidence/after-tests.txt)

## Prior reports and attempted fixes

Issue #5383 and PR #5404 fixed predecessor and successor selection for a directed simple graph. Earlier PR #4948 also addressed directed simple graphs. The current test suite and changelog document those changes. Exact tracker searches in issue and pull request titles, bodies, and comments for `average_neighbor_degree` with multigraph, parallel edge, and self-loop terms found no earlier report or fix for the parallel-edge failure. [Issue #5383](https://github.com/networkx/networkx/issues/5383) · [PR #5404](https://github.com/networkx/networkx/pull/5404) · [PR #4948](https://github.com/networkx/networkx/pull/4948) · [Tracker search](https://github.com/networkx/networkx/issues?q=average_neighbor_degree)

## Update, December 23, 2026

ZackaryLoevseth reported this function and three others in NetworkX issue #9170 on December 23. Contributor rossbar closed it the same day, saying that the semantics of parallel edges are not always well defined or consistent across functions. The weighted result above, about 0.43, does not depend on that choice. It is below the degree of both neighbours, so it is not an average of them under any positive weights. An upstream change now looks unlikely. [Upstream issue](https://github.com/networkx/networkx/issues/9170) · [Review record](../../../archive/review-2026-12-23/README.md#upstream-reports-since-december-3)

[Review NETWORKX-001](https://github.com/1337isnot1337/scientific-correctness/issues/12) · [Default-branch comparison](../../../prior-art/default-branches.md#networkx-001)
