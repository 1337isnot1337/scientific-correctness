# NumPy weighted covariance screening

The current main pin is `f14ff1a5b61f361633abe7e708e28dd055837b70`.
The compiled current-branch wheel returns 1 for the sample variance of
`[1.0, 3.0]` with equal analytical weights of `1e-200`, and infinity
with equal weights of `1e200`. Both cases have exact sample variance 2.
Equal weights of 1 are a control and return 2.
[Compiled probe](probe.txt) · [Prior art search](prior-art.txt)

The source forms the product of combined and analytical weights
before using it in the degrees-of-freedom correction. The completed
report records cross-project prior art, verification, and the tested fix.
[Verified report](../README.md)
