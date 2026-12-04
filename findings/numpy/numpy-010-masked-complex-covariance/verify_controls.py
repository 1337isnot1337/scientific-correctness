"""Check masked complex covariance against a scalar exact-integer reference."""
from itertools import product

import numpy as np


def exact_cov(x, y, ddof):
    # Integer real/imaginary parts make the centered numerator exact here.
    n = len(x)
    return (n * sum(u * v.conjugate() for u, v in zip(x, y))
            - sum(x) * sum(y).conjugate()) / (n * (n-ddof))


rng = np.random.default_rng(8439)
checked = 0
for dtype, cols, masked in product(
        [np.complex64, np.complex128, np.clongdouble], [3, 8, 17], [False, True]):
    z = (rng.integers(-6, 7, (3, cols))
         + 1j*rng.integers(-6, 7, (3, cols))).astype(dtype)
    missing = np.zeros(cols, dtype=bool)
    if masked:
        missing[2::3] = True
    sample = np.ma.array(z, mask=np.broadcast_to(missing, z.shape).copy())
    original = sample.copy()
    observed = [[complex(v) for v in row[~missing]] for row in z]
    for ddof, rowvar in product([0, 1], [False, True]):
        ref = np.array([[exact_cov(x, y, ddof) for y in observed] for x in observed])
        arg = sample if rowvar else sample.T
        cov = np.ma.cov(arg, rowvar=rowvar, ddof=ddof)
        assert cov.dtype == np.result_type(dtype, np.float64)
        assert not np.ma.getmaskarray(cov).any()
        np.testing.assert_allclose(cov.data, ref, rtol=2e-14, atol=1e-14)
        checked += cov.size
        if ddof == 1:
            corr = np.ma.corrcoef(arg, rowvar=rowvar)
            scales = np.sqrt(np.diag(ref).real)
            assert not np.ma.getmaskarray(corr).any()
            np.testing.assert_allclose(corr.data, ref/np.outer(scales, scales),
                                       rtol=2e-14, atol=1e-14)
            checked += corr.size
    np.testing.assert_array_equal(sample.data, original.data)
    np.testing.assert_array_equal(sample.mask, original.mask)
print(checked, "covariance and correlation entries matched the scalar reference.")
for array in ([0, 1, 2], np.array([0., 1., 2.]), np.array(["0", "1", "2"]),
              np.array([0, 1, 2], dtype=object)):
    assert np.ma.cov(array) == 1
assert np.ma.is_masked(np.ma.cov(np.ma.array([1j, 4j], mask=[True, False])))
constant = np.ma.corrcoef([[1j, 1j, 1j], [0, 1j, 2j]])
np.testing.assert_array_equal(np.ma.getmaskarray(constant),
                              [[True, True], [True, False]])
print("Real-input conversions, insufficient observations and zero variance passed.")
