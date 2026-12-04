import numpy as np
import scipy
from scipy.signal import lombscargle


def least_squares_power(times, values, frequencies, weights):
    root_weights = np.sqrt(weights)
    target = values * root_weights
    centered = values - np.average(values, weights=weights)
    null_sse = np.sum(weights * centered**2)
    power = []
    for frequency in frequencies:
        phase = frequency * times
        design = np.column_stack([np.cos(phase), np.sin(phase), np.ones_like(times)])
        design *= root_weights[:, None]
        params = np.linalg.lstsq(design, target, rcond=None)[0]
        residual = target - design @ params
        power.append(1 - np.dot(residual, residual) / null_sse)
    return np.array(power)


print(f"SciPy runtime {scipy.__version__}")
times = np.arange(9) / 4
values = np.array([0., 0., 1., 2., 1., 0., 0., 2., -1.])
frequencies = np.array([0.5, 1., 2.])

for weights in (np.ones(9), np.array([1., 2., 3., 1., 4., 2., 1., 4., 0.])):
    expected = least_squares_power(times, values, frequencies, weights)
    print(f"weights={weights.tolist()}, least-squares={expected.tolist()}")
    for offset in (0, 1e9, 1e12, -1e12):
        shifted = np.where(weights > 0, values + offset, values)
        actual = lombscargle(
            times, shifted, frequencies, weights=weights, normalize=True, floating_mean=True
        )
        print(f"offset={offset:g}, power={actual.tolist()}")
