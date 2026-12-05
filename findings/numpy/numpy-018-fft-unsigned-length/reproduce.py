"""A clockwise rotation has frequency -1/4 cycle per sample."""
import platform
import numpy as np

print("Python", platform.python_version(), "NumPy", np.__version__, np.version.git_revision)
signal = np.array([1, -1j, -1, 1j])
peak = int(np.abs(np.fft.fft(signal)).argmax())
print("FFT magnitudes:", np.abs(np.fft.fft(signal)).tolist())
print("Expected grid: [0.0, 0.25, -0.5, -0.25]")
for length in (4, np.uint8(4), np.uint16(4), np.uint32(4), np.uint64(4)):
    with np.errstate(over="ignore"):
        try:
            axis = np.fft.fftfreq(length)
        except OverflowError as exc:
            print(type(length).__name__, type(exc).__name__, str(exc))
        else:
            print(type(length).__name__, axis.tolist(), "peak", peak, "frequency", axis[peak])
