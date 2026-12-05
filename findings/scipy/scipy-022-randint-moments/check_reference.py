"""Check typed endpoint arithmetic and independently sum small discrete supports."""

from fractions import Fraction
import numpy as np
from scipy.stats import randint

from reproduce import reference


def enumerate_moments(a, b):
    n = b - a
    mean = sum(map(Fraction, range(a, b))) / n
    m2, m3, m4 = [sum((k - mean) ** j for k in range(a, b)) / n for j in (2, 3, 4)]
    assert m3 == 0
    return float(mean), float(m2), 0.0, float(m4 / m2**2 - 3)


if __name__ == "__main__":
    failures = 0
    counts = {}

    def check(group, actual, expected):
        global failures
        ok = np.allclose(actual, expected, rtol=5e-16, atol=0, equal_nan=True)
        passed, total = counts.get(group, (0, 0))
        counts[group] = (passed + bool(ok), total + 1)
        failures += not ok

    rng = np.random.default_rng(5130)
    with np.errstate(all="ignore"):
        for dtype in (
            np.int8,
            np.uint8,
            np.int16,
            np.uint16,
            np.int32,
            np.uint32,
            np.int64,
            np.uint64,
        ):
            info = np.iinfo(dtype)
            starts = [int(info.min), int(info.max) - 48, 4]
            if info.min < 0:
                starts += [-30]
            for a in starts:
                for size in (2, 5, 16, 31):
                    lo, hi = dtype(a), dtype(a + size)
                    check(
                        "direct central moments on small supports",
                        randint.stats(lo, hi, moments="mvsk"),
                        enumerate_moments(a, a + size),
                    )
            for _ in range(12):
                a, b = sorted(
                    rng.integers(info.min, info.max, size=2, dtype=dtype).tolist()
                )
                if a != b:
                    check(
                        "full-width dtype samples",
                        randint.stats(dtype(a), dtype(b), moments="mvsk"),
                        reference(a, b),
                    )
        a = np.array([0, 2**32, 2**62 - 7], dtype=np.int64)
        b = np.array([2**32, 2**32 + 7, 2**62 + 1], dtype=np.uint64)
        actual = randint(a, b, loc=-4).stats(moments="mvsk")
        for i in range(3):
            ref = list(reference(a[i], b[i]))
            ref[0] -= 4
            check("mixed dtype, frozen and location", [v[i] for v in actual], ref)
        for a, b in [
            (np.int64(-(2**63)), np.uint64(2**63 + 3)),
            (np.int64(2**55 - 3), float(2**55)),
            (-1e154, 1e154),
        ]:
            check(
                "mixed and wide endpoints",
                randint.stats(a, b, moments="mvsk"),
                reference(a, b),
            )
        check("singleton and invalid input", randint.stats(7, 8), [7, 0])
        check("singleton and invalid input", randint.moment(3, 7, 8), 343)
        check("singleton and invalid input", randint.var(8, 7), np.nan)
    for group, (ok, total) in counts.items():
        print(f"{group}: {ok}/{total} matched")
    raise SystemExit(bool(failures))
