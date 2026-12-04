# SymPy overestimates distance between disjoint polygons with parallel edges

Reproduced on current SymPy master [1f573c2aacc](https://github.com/sympy/sympy/commit/1f573c2aaccabf924b98a59ea0e67efe2a989ace), source version `1.15.0rc2.post231.dev0+g1f573c2.uninstalled`, checked December 4, 2026 (America/Chicago). A closed upstream proposal already produced the correct result when replayed. This packet is listed with screened candidates. [Source verification](source-check.txt) · [Prior-art search](upstream-check.txt)

## Reproduction and reference

Run `python reproduce.py`. One unit square occupies `[0, 1] × [0, 1]`. The second occupies `[2, 3] × [y, y + 1]`. Their horizontal separation is one unit. The vertical projections overlap, so opposite boundary points at a shared height attain that distance. The exact distance is 1.

| Vertical offset | Current master | Expected and patched |
| --- | --- | --- |
| `1/2` | `sqrt(5)/2` | `1` |
| `1 - 10**-10` | `sqrt(100000000000000000001)/10000000000` | `1` |

Swapping the operands gives the same results. [Current output](repro-head.txt) · [Patched output](repro-patched.txt)

## Cause and local patch

When both calipers advance at the same angle, the implementation checks each edge against only the **next** endpoint of the other edge. The nearest pair in the first example includes a **current** endpoint. The distance update also compares both values at default floating-point precision, which can make a smaller exact distance appear equal to the current best. [Current code](https://github.com/sympy/sympy/blob/1f573c2aaccabf924b98a59ea0e67efe2a989ace/sympy/geometry/polygon.py#L1244-L1303) · [Precision control](precision-control.txt)

[fix.patch](fix.patch) checks both endpoints at a parallel-edge step and compares distances directly. The new regression failed on master. All 126 geometry tests passed with the patch, including slow tests. An interval-based reference agreed in all 112 rectangle comparisons, covering operand order, reversed vertex order, exact rational offsets and a rational rotation. The checks concern the parallel-edge step. The open angle-comparison and overlap work is tracked separately upstream. [Baseline failure](test-head.txt) · [Patched suite](test-all-geometry-patched.txt) · [Rectangle checks](check_rectangles.py) · [Rectangle results](rectangle-controls.txt)

## Upstream status

Open PR #28464 changes the angle comparisons and adds an overlap check. Its polygon changes applied to current master, and both examples still failed. Closed, unmerged PR #14633 proposed a larger rewrite for intersecting, nested, and disjoint polygons. Its distance code advances one polygon at a time and checks both current endpoints. I transplanted the original proposal's five relevant methods and caliper iterator into the current checkout and got the correct distance in both examples and both operand orders. That replay establishes prior art for a working approach. [Open PR #28464](https://github.com/sympy/sympy/pull/28464) · [Open PR replay](repro-pr-28464.txt) · [Closed PR #14633](https://github.com/sympy/sympy/pull/14633) · [Closed PR replay](repro-pr-14633.txt)
