from itertools import product
from unittest.mock import patch

import array_api_strict as strict
import numpy as np
from sklearn import config_context
from sklearn.metrics import max_error, median_absolute_error

DTYPES = [
    "bool",
    "int8",
    "uint8",
    "int16",
    "uint16",
    "int32",
    "uint32",
    "int64",
    "uint64",
]


def values(dtype):
    if dtype == "bool":
        return [False, True]
    limits = np.iinfo(dtype)
    values = {limits.min, limits.min + 1, limits.max - 1, limits.max, 0, 1, 2, -1}
    for bit in (8, 15, 16, 24, 31, 32, 53, 63):
        for sign, offset in product((-1, 1), (-1, 0, 1)):
            values.add(sign * 2**bit + offset)
    return sorted(value for value in values if limits.min <= value <= limits.max)


def check(backend, force_float32=False):
    total = 0
    pairs = 0
    for left_dtype, right_dtype in product(DTYPES, repeat=2):
        left, right = zip(
            *product(values(left_dtype), values(right_dtype)), strict=True
        )
        expected = [
            float(abs(int(a) - int(b))) for a, b in zip(left, right, strict=True)
        ]
        observed = backend.asarray(left, dtype=getattr(backend, left_dtype))
        predicted = backend.asarray(right, dtype=getattr(backend, right_dtype))
        for_max = max_error(observed, predicted)
        per_column = median_absolute_error(
            observed[None, :], predicted[None, :], multioutput="raw_values"
        )
        if force_float32:
            np.testing.assert_array_max_ulp(
                np.asarray(per_column, dtype=np.float32),
                np.asarray(expected, dtype=np.float32),
                maxulp=1,
            )
            np.testing.assert_array_max_ulp(
                np.float32(for_max), np.float32(max(expected)), maxulp=1
            )
        else:
            np.testing.assert_array_equal(np.asarray(per_column), expected)
            assert for_max == max(expected)
        total += len(expected)
        pairs += 1
    print(f"{backend.__name__}: {total} residuals and {pairs} maxima", end="")
    print(
        " within 1 float32 ULP" if force_float32 else " match rounded Python integers"
    )


for backend in (np, strict):
    with config_context(array_api_dispatch=backend is strict):
        check(backend)

with (
    config_context(array_api_dispatch=True),
    patch(
        "sklearn.metrics._regression._max_precision_float_dtype",
        side_effect=lambda xp, device: xp.float32,
    ),
):
    check(strict, force_float32=True)
