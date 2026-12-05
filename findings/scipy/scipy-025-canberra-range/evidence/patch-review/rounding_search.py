"""Search the overflow threshold for two positive coordinates with a common weight."""

import itertools
from fractions import Fraction as F
import numpy as np
from scipy.spatial.distance import canberra, pdist, cdist

h = np.finfo(float).max
H = F(h)


def step(x, i):
    for _ in range(abs(i)):
        x = np.nextafter(x, np.inf if i > 0 else 0.0)
    return x


def results():
    terms = []
    for y in [
        1 / 64,
        1 / 20,
        1 / 16,
        1 / 10,
        1 / 8,
        1 / 6,
        1 / 4,
        1 / 3,
        1 / 2,
        2 / 3,
        1.0,
    ]:
        for offset in range(-8, 9):
            x = step(3 * y, offset)
            r = (F(x) - F(y)) / (F(x) + F(y))
            old = h * abs(x - y) / (abs(x) + abs(y))
            terms.append((x, y, r, old, offset))
    total = 0
    buckets = {}
    sum_overflow = []
    top_spacing = H - F(np.nextafter(h, 0.0))
    for (x, y, r, o, i), (z, t, s, p, j) in itertools.combinations_with_replacement(
        terms, 2
    ):
        total += 1
        e = (r + s) * H
        try:
            answer = float(e)
        except OverflowError:
            answer = np.inf
        u = [x, z]
        v = [y, t]
        w = [h, h]
        observed = pdist([u, v], "canberra", w=w)[0]
        observed_c = cdist([u], [v], "canberra", w=w)[0, 0]
        assert observed == observed_c
        key = (
            "within range"
            if e <= H
            else "rounds finite"
            if np.isfinite(answer)
            else "rounds inf",
            bool(np.isfinite(o + p)),
            bool(np.isfinite(observed)),
        )
        if key == ("rounds inf", False, True):
            sum_overflow.append(
                (not (np.isfinite(o) and np.isfinite(p)), float((e - H) / top_spacing))
            )
        xs = buckets.setdefault(key, [])
        xs.append((abs(i) + abs(j), x, z, y, t, answer))
    print(total, "pair sums")
    if sum_overflow:
        print("Changed inf-to-finite at true overflow:", len(sum_overflow))
        print("Old single product overflowed:", sum(int(b) for b, _ in sum_overflow))
        print(
            "Largest true excess over maxfloat, in spacings at maxfloat:",
            max(v for _, v in sum_overflow),
        )
    for k, vals in sorted(buckets.items()):
        print(k, len(vals))
        if k[1] and not k[2] and k[0] != "rounds inf":
            print("first direct public calls:")
            _, x, z, y, t, expected = min(vals)
            u = [x, z]
            v = [y, t]
            w = [h, h]
            print("u =", u, "v =", v, "expected", expected)
            print(
                "scalar / pdist / cdist",
                canberra(u, v, w=w),
                pdist([u, v], "canberra", w=w)[0],
                cdist([u], [v], "canberra", w=w)[0, 0],
            )


with np.errstate(all="ignore"):
    results()
