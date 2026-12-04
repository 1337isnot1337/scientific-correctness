# Xarray weighted quantile integer overflow is covered by an open PR

Xarray's weighted quantile implementation on [main 3539ba4f1585](https://github.com/pydata/xarray/commit/3539ba4f15850b2eb4ff5cff2e8ddc11feabf3da) squares weights in their original dtype when calculating Kish's effective sample size. That arithmetic can wrap for narrow integer weights. Open [PR #11882](https://github.com/pydata/xarray/pull/11882) already promotes the weights before that calculation, including explicit uint8 coverage. This candidate was excluded from the new findings.
