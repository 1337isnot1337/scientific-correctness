"""Check FFT bin ordering with independent centered modular arithmetic."""
from fractions import Fraction
import platform
import warnings

import numpy as np


def signed_bin(k, n):
    return (k+n//2) % n - n//2


if __name__ == "__main__":
    print(platform.python_version(), "NumPy", np.__version__, platform.machine())
    count = 0
    with warnings.catch_warnings(record=True) as seen:
        warnings.simplefilter("always")
        for t in (int, np.int8, np.int16, np.int32, np.int64,
                  np.uint8, np.uint16, np.uint32, np.uint64):
            for n in [1, 2, 3, 4, 5, 15, 32, 65, 127, 128, 255]:
                if t is np.int8 and n>127:
                    continue
                for spacing in [1., -0.125, 2.5]:
                    grid = np.fft.fftfreq(t(n), d=spacing, device="cpu")
                    oracle = np.array([float(Fraction(signed_bin(k,n),n)/Fraction(spacing))
                                       for k in range(n)])
                    np.testing.assert_allclose(grid, oracle, rtol=3e-16, atol=0)
                    assert grid.shape == (n,) and grid.dtype == np.float64
                    count += 1
        print(count, "grid comparisons matched, including odd/even Nyquist conventions")
        for t in [np.uint8, np.uint16, np.uint32, np.uint64]:
            n=9
            time=np.arange(n)
            # Complex DFT of the -3 bin peaks at index 6.
            wave=np.exp(-2j*np.pi*3*time/n)
            peak=int(np.argmax(np.abs(np.fft.fft(wave))))
            np.testing.assert_equal(peak,6)
            np.testing.assert_allclose(np.fft.fftfreq(t(n))[peak],-1/3)
        print("All four unsigned scalar dtypes labeled the known negative-frequency peak")
    assert not seen
    print("No warnings")
