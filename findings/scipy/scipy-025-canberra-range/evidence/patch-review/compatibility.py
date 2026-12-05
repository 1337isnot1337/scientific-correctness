import itertools
import warnings

import numpy as np
from scipy.spatial import distance as dist


def paths(x, y, w=None):
    kw = {} if w is None else {"w": w}
    yield "canberra", lambda: dist.canberra(x, y, **kw)
    for metric in ("canberra", dist.canberra, "test_canberra"):
        name = metric if isinstance(metric, str) else "callable"
        yield "p-" + name, lambda metric=metric: dist.pdist([x, y], metric, **kw)[0]
        yield (
            "c-" + name,
            lambda metric=metric: dist.cdist([x], [y], metric, **kw)[0, 0],
        )


def observed(f):
    with np.errstate(all="ignore"), warnings.catch_warnings():
        warnings.simplefilter("ignore")
        try:
            value = f()
        except Exception as exc:
            return type(exc).__name__
        if np.isnan(value):
            return "nan"
        if np.isposinf(value):
            return "inf"
        return (float(value), str(value.dtype))


def main():
    for (x, y), w in itertools.product(
        [(np.inf, 2.0), (-np.inf, np.inf), (np.nan, 0.0), (-0.0, 0.0), (3.0, 2.0)],
        [None, [0.0], [np.inf], [np.nan], [-1.0]],
    ):
        result = dict((name, observed(f)) for name, f in paths([x], [y], w))
        print(x, y, w, result)
    for (x, y), w in itertools.product(
        [(2 + 3j, 2 + 4j), (1j, -2j), (complex(np.nan, 1), 1j)], [None, [2.0]]
    ):
        for name, f in paths([x], [y], w):
            with np.errstate(all="ignore"), warnings.catch_warnings():
                warnings.simplefilter("ignore")
                try:
                    v = f()
                    out = (complex(v), str(v.dtype))
                except Exception as exc:
                    out = type(exc).__name__
                print("complex", x, y, w, name, out)
    for dtype in [np.float16, np.float32, np.float64, np.longdouble, np.int64]:
        print(
            "dtype",
            np.dtype(dtype).name,
            [
                (name, observed(f))
                for name, f in paths(np.array([2], dtype), np.array([3], dtype))
            ],
        )
    print("empty", [(name, observed(f)) for name, f in paths([], [])])
    np.testing.assert_array_equal(
        dist.canberra(np.empty((2, 0)), np.empty((1, 0))), [0.0, 0.0]
    )


if __name__ == "__main__":
    main()
