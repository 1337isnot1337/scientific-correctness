"""Check MAD against exact samples and exercise NumPy call semantics."""

import warnings
import numpy as np
import scipy
from scipy.stats import median_abs_deviation as mad
from reference import reference, samples


def main():
    count = 0
    bad = []
    for dtype in (
        np.dtype("int64"),
        np.dtype("uint64"),
        np.dtype(">i8"),
        np.dtype(">u8"),
        np.dtype("int32"),
        np.dtype("uint32"),
    ):
        bounds = np.iinfo(dtype)
        for xs in samples(int(bounds.min), int(bounds.max)):
            arr = np.array(xs, dtype=dtype)
            ref = reference(xs)
            val = mad(arr)
            if not np.isclose(val, ref, rtol=3e-15, atol=0):
                bad.append((str(dtype), xs, float(val), ref))
            count += 1
    print(
        count,
        "NumPy signed/unsigned and native/swapped-endian samples;",
        len(bad),
        "failures",
    )
    if bad:
        print("first failure", bad[0])
    table = np.array(
        [
            [2**60, 2**60 + 1, 2**60 + 2, 2**60 + 8],
            [-(2**60), -(2**60) + 11, -(2**60) + 3, -(2**60) - 3],
        ],
        dtype=np.int64,
    )
    for ax in [None, 0, 1, -1]:
        reduced = mad(table, axis=ax, keepdims=True)
        expected = (
            np.apply_along_axis(reference, ax, table)
            if ax is not None
            else reference(table.ravel())
        )
        shape = (
            tuple(1 if i == ax % table.ndim else s for i, s in enumerate(table.shape))
            if ax is not None
            else (1, 1)
        )
        np.testing.assert_equal(reduced, np.asarray(expected).reshape(shape))
    origins = np.array(
        [
            [np.iinfo(np.int64).min, 2**60, 2**60 + 1, 2**60 + 2, 2**60 + 7],
            [5, -(2**60) + 1, -(2**60) + 4, -(2**60) + 5, -(2**60) + 8],
        ],
        dtype=np.int64,
    )
    for mask in (
        [[1, 1, 1, 0, 0], [0, 0, 0, 1, 0]],
        [[1, 0, 0, 0, 0], [1, 1, 1, 1, 0]],
    ):
        m = np.ma.array(origins, mask=mask)
        expected = [reference(row.compressed()) for row in m]
        np.testing.assert_equal(mad(m, axis=1), expected)
    flags = []

    def custom(x, axis):
        flags.append((np.array_equal(x, table), x.dtype))
        return np.min(x, axis=axis)

    observed = mad(table, axis=1, center=custom)
    assert flags and all(t == np.int64 for _, t in flags)
    # The decorated public path may transpose axes before invoking custom.
    assert any(same for same, _ in flags)
    expected = [reference_custom_min(row) for row in table]
    np.testing.assert_equal(observed, expected)
    np.testing.assert_equal(
        mad(table, axis=1, center=np.median), [reference(row) for row in table]
    )
    np.testing.assert_allclose(
        mad(table, axis=1, scale="normal"),
        np.asarray([reference(row) for row in table]) / 0.6744897501960817,
    )
    np.testing.assert_equal(
        mad(table, axis=1, scale=[1, 2]),
        np.array([reference(row) for row in table]) / [1, 2],
    )
    for policy, expect in [("omit", 1.0), ("propagate", np.nan)]:
        np.testing.assert_equal(mad([1.0, 2.0, 3.0, np.nan], nan_policy=policy), expect)
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        np.testing.assert_equal(mad(np.empty(0, dtype=np.int64)), np.nan)
    print(
        "Axis, keepdims, masking, default/explicit median, custom center, scaling, floating NaN and empty controls passed"
    )
    if bad:
        raise AssertionError(f"{len(bad)} wrong samples")


def reference_custom_min(row):
    lo = min(map(int, row))
    from reference import median

    return float(median(sorted(int(v) - lo for v in row)))


if __name__ == "__main__":
    print("SciPy", scipy.__version__, "NumPy", np.__version__)
    main()
