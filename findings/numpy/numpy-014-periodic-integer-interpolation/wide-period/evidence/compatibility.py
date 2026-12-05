"""Record existing results and exceptions outside the corrected large integer examples."""
import json
import warnings
import numpy as np


def outcome(x, xp, fp, p):
    with warnings.catch_warnings(record=True) as w:
        warnings.simplefilter('always')
        try:
            v = np.asarray(np.interp(x, xp, fp, period=p))
            result = (str(v.dtype), v.shape, v.tobytes().hex())
        except (ValueError, OverflowError, TypeError) as e:
            result = type(e).__name__, str(e)
        return result, [a.category.__name__ for a in w]


if __name__ == '__main__':
    samples = []
    for p in (4, 4., 2.5, np.array([4.]), 2**60, np.float64(np.inf), float('nan'), None):
        for fp in ([0., 1., 2.], [0+2j, 1+3j, 2-1j], [1., -np.inf, np.nan]):
            for q in (0.75, 1, np.array(0), np.array([[0, 1], [1, 2]]), np.array([0, 1], dtype=object),
                      np.array([1+2j]), [1+2j], [0., np.nan, np.inf], np.empty((2, 0))):
                samples.append(outcome(q,[0., 1., 2.], fp, p))
    for p in (2**60, 4):
        for bad in (np.empty((2, 3)), [], [np.nan, 1.], [np.inf, 1.]):
            samples.append(outcome([0, 1], bad, [1, 2], p))
    print(json.dumps(samples))
