"""An ordinary, well-conditioned fit to three complex coordinates."""
import numpy as np

x = np.array([0, 1j, 2j])
y = 1 + 2 * x
coefficients, covariance = np.polyfit(x, y, 1, cov="unscaled")
expected = np.array([[1 / 2, 1j / 2], [-1j / 2, 5 / 6]])
print("NumPy", np.__version__)
print("coefficients:", np.round(coefficients, 8))
print("unscaled covariance:\n", np.round(covariance, 8))
print("reference:\n", np.round(expected, 8))
print("Hermitian:", np.allclose(covariance, covariance.conj().T))
