from itertools import product
from math import sqrt
from warnings import catch_warnings, simplefilter

import numpy as np

from reproduce import variance_reference

cases = [
    (np.float16, np.float32, 384),
    (np.float16, np.float64, 384),
    (np.float32, np.float64, 2.**70),
    (np.float32, np.float64, 2.**-90),
    (np.complex64, np.complex128, complex(2.**70, 2.**70)),
    (np.complex64, np.complex128, complex(2.**-90, 2.**-90)),
]
count = 0
for (in_dtype, out_dtype, scale), ddof, function in product(
    cases, (0, 1), (np.nanvar, np.nanstd)
):
    a = np.array([
        [-scale, scale, np.nan, scale / 16, 0],
        [scale, scale / 4, np.nan, -scale, -scale / 2],
        [np.nan, scale / 16, np.nan, -scale, scale],
    ], dtype=in_dtype)
    original = a.copy()
    where = np.array([True, True, True, False, True])
    reference = []
    for row in a:
        variance = float(variance_reference(row[where & ~np.isnan(row)], ddof))
        reference.append(variance if function is np.nanvar else sqrt(variance))
    out = np.empty((3, 1), dtype=out_dtype)
    result = function(a, axis=-1, dtype=out_dtype, ddof=ddof, where=where,
                      keepdims=True, out=out)
    assert result is out
    np.testing.assert_allclose(result[:, 0], reference,
                               rtol=4 * np.finfo(out_dtype).eps, atol=0)
    np.testing.assert_array_equal(a, original)
    count += len(reference)

# Complex observations can use a real accumulation/output dtype without
# dropping the imaginary component of the deviations.
a = np.array([complex(2.**70, 2.**70), complex(-2.**70, -2.**70), np.nan],
             dtype=np.complex64)
np.testing.assert_equal(np.nanvar(a, dtype=np.float64, mean=np.complex128(0)),
                        2.**141)
np.testing.assert_allclose(np.nanstd(a, dtype=np.float64, mean=np.complex128(0)),
                           sqrt(2.**141), rtol=1e-15)

# Default outputs and all-missing slices have their existing behavior.
with catch_warnings(record=True) as caught:
    simplefilter("always")
    all_missing = np.nanvar(np.array([np.nan], dtype=np.float16), dtype=np.float64)
assert len(caught) == 1 and "Degrees of freedom" in str(caught[0].message)
assert np.isnan(all_missing) and all_missing.dtype == np.dtype(np.float64)
assert np.nanvar(np.array([1, 2, 3, np.nan], dtype=np.float32)).dtype == np.float32

print(f"{count} row-wise statistics agreed with exact rational variances.")
print("Complex deviations with real output, all-missing slices, default dtype,")
print("output identity and input preservation also passed.")
