import itertools
from fractions import Fraction as F
import numpy as np
from scipy.spatial import distance as dist
from scipy.spatial.distance import _distance_wrap as wrap
from check import exact


def main():
    typ = np.longdouble
    info = np.finfo(typ)
    s = np.nextafter(typ(0), typ(1))
    h = info.max
    hc = np.nextafter(h, typ(0))
    delta = h - hc
    X = np.array([h, hc, -h, h / 2, 7 * s, 3 * s, -3 * s, 0], dtype=typ)[:, None]
    w0 = typ(float.fromhex("0x1p-1000"))
    count = 0
    for i, j in itertools.combinations(range(len(X)), 2):
        x, y = X[i], X[j]
        a, b = F(*x[0].as_integer_ratio()), F(*y[0].as_integer_ratio())
        target = abs(a - b) / (abs(a) + abs(b))
        for w in (None, w0, typ(0), typ(8.0)):
            kw = {} if w is None else {"w": [w]}
            ref = target * (F(1) if w is None else F(*w.as_integer_ratio()))
            for z in [
                dist.canberra(x, y, **kw),
                dist.cdist([x], [y], "canberra", **kw)[0, 0],
                dist.pdist([x, y], "canberra", **kw)[0],
            ]:
                assert z.dtype == np.dtype(typ)
                assert np.isfinite(z), (i, j, w, z)
                measured = F(*z.as_integer_ratio())
                assert abs(ref - measured) <= abs(ref) * F(
                    *float(4 * info.eps).as_integer_ratio()
                ) + F(*s.as_integer_ratio()), (i, j, w)
                count += 1
    print(count, "native x87 scalar and optimized outputs, mantissa bits", info.nmant)
    h = np.finfo(float).max
    X = np.asarray([[h], [-h], [h / 2], [np.nextafter(h, 0.0)], [0.0]])
    Y = X[::2].copy()
    p = np.empty(10)
    c = np.empty((len(X), len(Y)))
    wrap.pdist_canberra_double_wrap(X, p)
    wrap.cdist_canberra_double_wrap(X, Y, c)
    pr = [exact(x, y, [1]) for x, y in itertools.combinations(X, 2)]
    cr = [exact(x, y, [1]) for x, y in itertools.product(X, Y)]
    np.testing.assert_allclose(p, pr, atol=0, rtol=np.finfo(float).eps * 3)
    np.testing.assert_allclose(c.ravel(), cr, atol=0, rtol=np.finfo(float).eps * 3)
    print(p.size + c.size, "legacy C-extension entries")
    # With NumPy's default underflow policy, an otherwise-correct result should not warn.
    import warnings

    with warnings.catch_warnings(record=True) as caught:
        warnings.simplefilter("always")
        s = np.nextafter(0.0, 1.0)
        h = np.finfo(float).max
        x = np.array([[h, h], [h, s]])
        y = np.array([[h / 2, -h], [s, h]])
        z = dist.canberra(x, y, w=np.array([[1.0, 0.5], [2.0, 2.0]]))
        np.testing.assert_allclose(z, [1 / 3 + 0.5, 4.0])
        assert not caught, caught
    print("default warnings clean on mixed scales")


if __name__ == "__main__":
    main()
