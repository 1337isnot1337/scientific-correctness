import numpy as np
import scipy
from scipy.signal import lombscargle


times = np.array([0., 0.15, 0.47, 0.8, 1.6])
values = np.array([1., 3., -2., 1., 0.5])
frequencies = np.array([0.5, 2.])
weights = np.array([1., 0.75, 0.5, 1., 0.])

root = np.sqrt(weights)
target = values * root
null_sse = np.sum(weights * (values - np.average(values, weights=weights))**2)
reference = []
for frequency in frequencies:
    angle = frequency * times
    design = np.column_stack([np.cos(angle), np.sin(angle), np.ones_like(times)])
    design *= root[:, None]
    fit = np.linalg.lstsq(design, target, rcond=None)[0]
    residual = target - design @ fit
    reference.append(1 - np.dot(residual, residual) / null_sse)

print(f"SciPy runtime {scipy.__version__}", flush=True)
print(f"Least-squares reference: {np.asarray(reference).tolist()}", flush=True)
for exponent in (-1032, 0, 1023):
    scaled = np.ldexp(weights, exponent)
    assert np.isfinite(scaled).all()
    print(f"Weights scaled by 2**{exponent}: {scaled.tolist()}", flush=True)
    actual = lombscargle(
        times, values, frequencies, weights=scaled, normalize=True, floating_mean=True
    )
    print(f"Normalized power: {actual.tolist()}", flush=True)
