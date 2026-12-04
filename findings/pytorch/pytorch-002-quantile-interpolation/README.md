# PyTorch quantile interpolation overflow screening

With the PyTorch CPU nightly `2.17.0.dev20261203+cpu`, the median of
`[-finfo.max, finfo.max]` under default linear interpolation is `-inf` in both
float32 and float64. Midpoint interpolation also returns `-inf`. The exact
interpolated median is zero. For the same pair, exact linear interpolation
at probabilities 0.25 and 0.75 gives `-finfo.max / 2` and `finfo.max / 2`,
respectively. The CPU probe gives `inf` and `-inf`.
[Probe output](evidence/quantile-output.txt)

PyTorch main `baa569be7876aa4196432e180a24a6d5edcde271` passes quantile
interpolation to `lerp`. For these endpoints, computing the difference
`end - self` overflows even though the interpolated value is representable.
Open PR #202046 already describes this exact `lerp` failure at opposite
float32 extrema with weight 0.5 in the context of an optimizer discussion.
The quantile example is another way to reach the same known failure. It
was set aside because of that prior art.
[Quantile source](https://github.com/pytorch/pytorch/blob/baa569be7876aa4196432e180a24a6d5edcde271/aten/src/ATen/native/Sorting.cpp#L480-L505) · [Interpolation source](https://github.com/pytorch/pytorch/blob/baa569be7876aa4196432e180a24a6d5edcde271/aten/src/ATen/native/Lerp.h#L23-L36) · [Existing discussion](https://github.com/pytorch/pytorch/pull/202046) · [Search records](evidence/quantile-prior-art.txt)

[Review PYTORCH-002](https://github.com/1337isnot1337/scientific-correctness/issues?q=is%3Aissue+PYTORCH-002+in%3Atitle) · [Default-branch comparison](../../../prior-art/default-branches.md#pytorch-002)
