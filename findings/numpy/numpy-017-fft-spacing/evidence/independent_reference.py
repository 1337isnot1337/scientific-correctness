"""Check FFT frequency axes against exact periods and a known 100-second signal."""

from fractions import Fraction
import platform

import numpy as np


def expected_grid(n, d, real):
    # Aliasing repeats with frequency 1/d. Select the documented Nyquist sign
    # by type of transform, so each integer cycle count appears exactly once.
    elapsed = n * Fraction(float(d))
    cycles = range(1 + n//2) if real else (i if 2*i < n else i-n for i in range(n))
    return np.array([float(Fraction(k)/elapsed) for k in cycles])


def report(name, n, d):
    for func, real in [(np.fft.fftfreq, False), (np.fft.rfftfreq, True)]:
        with np.errstate(all="ignore"):
            actual = func(n, d)
        expected = expected_grid(n, d, real)
        print(f"{name}, {func.__name__}: bin 1 {actual[1]:.17g}, "
              f"reference {expected[1]:.17g}, "
              f"exact matches {np.count_nonzero(actual == expected)}/{len(actual)}")


if __name__ == "__main__":
    print("Python", platform.python_version(), "NumPy", np.__version__, np.version.git_revision)
    # Four sample intervals per repeat, with 25 seconds between samples.
    signal = np.array([1, 0, -1, 0] * 2)
    k = np.abs(np.fft.rfft(signal)).argmax()
    for d in [25, np.int8(25)]:
        with np.errstate(all="ignore"):
            inferred = np.fft.rfftfreq(len(signal), d)[k]
        print(f"100-second oscillation, d={type(d).__name__}: peak {k}, "
              f"frequency {inferred:.17g} Hz, reference 0.01 Hz")
        report(type(d).__name__+" sample interval", 8, d)
    report("exact powers of two, float16 positive spacing", 8, np.float16(8192))
    report("exact powers of two, float32 positive spacing", 8, np.float32(2.0**126))
    report("binary64 very large spacing", 8, 2.0**1023)
    report("binary64 very small spacing, finite bin labels", 8, 2.0**-1024)
