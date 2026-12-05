"""Compare frozen, broadcast and shifted calls with exact finite-support moments."""
import itertools

import numpy as np
from scipy.stats import betabinom

from reproduce import reference

if __name__ == "__main__":
    shapes = [(1.5, 3.), (3., 1.5), (1., 1.), (1e17, 2.), (2., 1e17), (1e160,1e160)]
    trials = [1, 3, 6]
    n = np.array(trials)[:, None]
    a, b = np.array(shapes).T
    dist = betabinom(n, a, b, loc=-3)
    expected = np.array([[reference(x, *pair) for pair in shapes] for x in trials])
    expected[:, :, 0] -= 3
    with np.errstate(all="ignore"):
        for length in (1, 2, 3, 4):
            for subset in itertools.combinations("mvsk", length):
                use = "".join(subset)
                out = dist.stats(moments=use)
                for key, arr in zip(use, (out,) if length == 1 else out):
                    np.testing.assert_allclose(arr, expected[:, :, "mvsk".index(key)],
                                               rtol=2e-14, atol=1e-15)
    special = type(betabinom)(name="special", badvalue=-23.)
    np.testing.assert_equal(special.mean([0, -1], 1, 1), [0, -23])
    print("15 moment selections over 18 broadcast inputs matched the shifted finite-support reference.")
    print("Custom invalid value and zero-trial mean matched.")
