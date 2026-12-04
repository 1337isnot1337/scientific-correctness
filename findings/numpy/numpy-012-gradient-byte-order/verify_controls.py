"""Compare derivatives to exact polynomials with known coordinate offsets."""

import numpy as np
from numpy.testing import assert_allclose, assert_array_equal


def main():
    elapsed = np.array([0, 1, 3, 8, 10])
    checked = 0
    for kind in ['i2', 'u2', 'i4', 'u4', 'i8', 'u8']:
        dt = np.dtype(kind)
        limits = np.iinfo(dt)
        for offset in [limits.min, 251, limits.max-10]:
            for order in ['=', 'S']:
                dtype = dt.newbyteorder(order)
                x = np.array([int(t) + int(offset) for t in elapsed], dtype=dtype)
                for step in [1, -1]:
                    xx = x[::step]
                    t = elapsed[::step]
                    before = xx.tobytes()
                    for edge in [1, 2]:
                        slope = np.gradient(3*t-4, xx, edge_order=edge)
                        assert_allclose(slope, 3., rtol=2e-14)
                    assert_allclose(np.gradient(t*t, xx, edge_order=2), 2*t,
                                    atol=1e-13, rtol=2e-14)
                    checked += 1
                    assert xx.tobytes() == before
    for dt in [np.dtype('i8'), np.dtype('u8')]:
        for order in ['=', 'S']:
            x = np.array([np.iinfo(dt).min, np.iinfo(dt).max],
                         dtype=dt.newbyteorder(order))
            assert_array_equal(np.gradient([0., float(2**64-1)], x), 1.)
    print(f'{checked} signed/unsigned grids passed affine and quadratic checks.')
    print('Both byte orders passed the full 64-bit span checks.')


if __name__ == '__main__':
    main()
