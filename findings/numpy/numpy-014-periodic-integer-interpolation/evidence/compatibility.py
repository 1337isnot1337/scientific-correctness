"""Print representative established interpolation behavior for differential checks."""
import json
import warnings
import numpy as np

def outcome(x, xp, fp, **kwargs):
    with warnings.catch_warnings(record=True) as seen:
        warnings.simplefilter("always")
        try:
            y = np.asarray(np.interp(x, xp, fp, **kwargs))
            out = (str(y.dtype), y.shape, y.tobytes().hex())
        except (ValueError, TypeError, OverflowError) as exc:
            out = type(exc).__name__, str(exc)
        return out, [w.category.__name__ for w in seen]

if __name__ == "__main__":
    out = []
    for q in (1.25, np.array(1.25), [np.nan, 1.25, -1.25, np.inf], np.empty((2, 0)),
              [[0, 1], [2, 3]], ['0', '1'], [1+2j], np.array([1+2j]), np.array([1, 2], dtype=object)):
        for p in (None, 4., np.float32(2.5), np.inf, np.nan, 0, np.array([4.])):
            for fp in ([1., 2., 3.], [1-2j, 2+3j, 3.], [1., np.nan, np.inf]):
                out.append(outcome(q, [.0, .75, 1.5], fp, period=p, left=-10, right=10))
    print(json.dumps(out))
