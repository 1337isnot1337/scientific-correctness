"""Check signed Fourier modes independently of the sample-spacing implementation."""

from fractions import Fraction
import platform

import numpy as np


def verify(n):
    size = int(n)
    # Each DFT output index represents a residue class modulo the sample count.
    # Identify its unique representative in [-n/2,n/2), with exact arithmetic.
    centered = [k if 2*k < size else k-size for k in range(size)]
    exact = [float(Fraction(k, size)) for k in centered]
    try:
        with np.errstate(all="ignore"):
            axis = np.fft.fftfreq(n, 1)
    except OverflowError as exc:
        print(f"{type(n).__name__}({n}), full axis: {type(exc).__name__}: {exc}")
    else:
        print(f"{type(n).__name__}({n}), full axis: final {axis[-1]:.17g}, "
              f"reference {exact[-1]:.17g}, matching count "
              f"{np.count_nonzero(np.isclose(axis, exact, rtol=3e-16, atol=0))}/{size}")
    real = np.fft.rfftfreq(n, 1)
    expected = [float(Fraction(k, size)) for k in range(size//2 + 1)]
    print(f"  real-transform control {np.allclose(real, expected, rtol=3e-16, atol=0)}")


if __name__ == "__main__":
    print("Python", platform.python_version(), "NumPy", np.__version__, np.version.git_revision)
    # One clockwise rotation in four unit sample intervals, f = -1/4.
    z = np.array([1, -1j, -1, 1j])
    print("spectral magnitudes", abs(np.fft.fft(z)).tolist())
    k = int(abs(np.fft.fft(z)).argmax())
    for n in [4, np.uint8(4)]:
        with np.errstate(all="ignore"):
            f = np.fft.fftfreq(n, 1)[k]
        print(f"clockwise signal with {type(n).__name__} length: bin {k}, "
              f"frequency {f:.17g}, reference -0.25")
    for n in [4, np.int16(5), np.uint8(4), np.uint16(5), np.uint32(8),
              np.uint64(4), np.uint8(1)]:
        verify(n)
