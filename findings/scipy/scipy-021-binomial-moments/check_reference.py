"""Check moments against exact sums over the support and public-call controls."""

import numpy as np
from scipy.stats import bernoulli, binom

from reproduce import reference


if __name__ == "__main__":
    failures = 0
    counts = {}

    def check(group, actual, expected):
        global failures
        equal = np.allclose(actual, expected, rtol=2e-14, atol=0, equal_nan=True)
        ok, total = counts.get(group, (0, 0))
        counts[group] = ok + bool(equal), total + 1
        if not equal:
            failures += 1

    with np.errstate(all="ignore"):
        for dtype in [np.float16, np.float32, np.float64]:
            near = np.nextafter(dtype(1), dtype(0))
            values = [
                0,
                1,
                0.125,
                0.5,
                0.75,
                near,
                1 - float(near),
                np.nextafter(dtype(0.5), dtype(0)),
            ]
            for p0 in values:
                p = dtype(p0)
                for n in (0, 1, 2, 5, 9, 17):
                    ref = reference(n, p)
                    check(
                        "binomial finite-support comparisons",
                        binom.stats(np.int8(n), p, moments="mvsk"),
                        ref,
                    )
                ref = reference(1, p)
                check(
                    "Bernoulli finite-support comparisons",
                    bernoulli(p).stats(moments="mvsk"),
                    ref,
                )
        for p in [
            0.0,
            1.0,
            0.5,
            2.0**-53,
            2.0**-600,
            2.0**-1000,
            np.finfo(float).smallest_subnormal,
        ]:
            for order in (1, 2, 3, 4, 7):
                check("Bernoulli raw moment controls", bernoulli.moment(order, p), p)
        ps = np.array([0.5, 0.25, np.nextafter(1.0, 0.0)])
        ns = np.array([[2], [5]])
        observed = binom(ns, ps, loc=3).stats(moments="mvsk")
        for i, n in enumerate(ns[:, 0]):
            for j, p in enumerate(ps):
                ref = list(reference(int(n), p))
                ref[0] += 3
                check(
                    "frozen broadcasting and location", [v[i, j] for v in observed], ref
                )
        for kwargs in [
            dict(p=0.25, loc=2, moments="sk"),
            dict(p=0.75, loc=-2, moments="sk"),
        ]:
            check(
                "Bernoulli keyword dispatch",
                bernoulli.stats(**kwargs),
                reference(1, kwargs["p"])[2:],
            )
    for group, (ok, total) in counts.items():
        print(f"{group}: {ok}/{total} matched")
    raise SystemExit(bool(failures))
