import numpy as np


checked = 0
for dtype in (np.complex64, np.complex128, np.clongdouble):
    limits = np.finfo(dtype)
    real_dtype = limits.dtype
    min_subnormal = limits.minexp - limits.nmant
    powers = [min_subnormal + 1, limits.minexp - 1, limits.minexp,
              -10, 0, 10, limits.maxexp - 1]
    scale = np.ldexp(np.ones(len(powers), dtype=real_dtype), powers)
    coefficients = np.asarray([[1, 1], [1, -1], [-1, 1], [-1, -1],
                               [1, 0], [0, -1], [1, 0.5], [-0.5, 1]],
                              dtype=real_dtype)
    values = np.empty((len(scale), len(coefficients)), dtype=dtype)
    values.real = scale[:, None] * coefficients[:, 0]
    values.imag = scale[:, None] * coefficients[:, 1]
    norms = np.sqrt(np.sum(coefficients**2, axis=-1))
    expected = np.empty_like(values)
    expected.real = coefficients[:, 0] / norms
    expected.imag = coefficients[:, 1] / norms
    out = np.empty_like(values)
    with np.errstate(over="raise", under="raise", invalid="raise"):
        np.sign(values, out=out)
    np.testing.assert_allclose(out, expected, atol=0, rtol=2 * limits.eps)
    np.testing.assert_allclose(np.hypot(out.real, out.imag), 1, rtol=2 * limits.eps)
    checked += values.size

print(f"{checked} comparisons across precisions, scales, orientations, and out= calls")
print("All tested magnitudes agree with one within two epsilons and raise no range exceptions")
