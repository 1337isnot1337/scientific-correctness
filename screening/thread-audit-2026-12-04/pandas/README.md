# pandas merge_asof integer overflow already has an open fix

The pandas development wheel 3.2.0.dev0+814.g2e82c4e selected key -128 as the nearest match for key 0 with right keys -128 and 1, all as int8 arrays. The exact distances are 128 and 1. The current branch's join implementation still contains the signed integer subtraction.

Open [PR #72333](https://github.com/pandas-dev/pandas/pull/72333) already covers that failure, integer and datetime keys, and tolerance handling. Its published patch also includes the int8 case. This candidate was excluded from the new findings.
