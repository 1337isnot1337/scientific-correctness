"""Check every pair of three-bit observations against exact weighted counts."""
from fractions import Fraction
from itertools import product

import numpy as np
from scipy.spatial.distance import cdist, pdist, russellrao


x = np.array(list(product([False, True], repeat=3)))
comparisons = 0
for weights in ([1., 1., 1.], [0., 7., 2.], [1., 2.**-54, 2.**-55],
                [2.**-55, 2.**-54, 1.], [2.**25, 1., 1.]):
    exact = [Fraction(w) for w in weights]
    denominator = sum(exact)
    expected = np.array([
        [float(sum(w for a, b, w in zip(u, v, exact) if not (a and b)) / denominator)
         for v in x] for u in x])
    for distances in (russellrao(x[:, None, :], x[None, :, :], w=weights),
                      cdist(x, x, 'russellrao', w=weights)):
        np.testing.assert_allclose(distances, expected, rtol=4*np.finfo(float).eps, atol=0)
        comparisons += distances.size
    condensed = pdist(x, 'russellrao', w=weights)
    np.testing.assert_allclose(condensed, expected[np.triu_indices(len(x), 1)],
                               rtol=4*np.finfo(float).eps, atol=0)
    comparisons += condensed.size

print(f"{comparisons} entries agree with exact fractions, with zero absolute tolerance.")
