from fractions import Fraction
from math import sqrt

import numpy as np


def variance_reference(samples, correction=0):
    """Exact mean and squared deviations of the stored binary values."""
    real = [Fraction(float(sample.real)) for sample in samples]
    imag = [Fraction(float(sample.imag)) for sample in samples]
    n = len(samples)
    mean_real, mean_imag = sum(real) / n, sum(imag) / n
    return sum((x - mean_real)**2 + (y - mean_imag)**2
               for x, y in zip(real, imag)) / (n - correction)


def main():
    print(f"NumPy {np.__version__}", flush=True)
    cases = [(np.float16, np.float64, 300),
             (np.float32, np.float64, 2.**70),
             (np.float32, np.float64, 2.**-90),
             (np.complex64, np.complex128, complex(2.**70, 2.**70))]
    for input_dtype, work_dtype, magnitude in cases:
        x = np.array([-magnitude, magnitude, np.nan], dtype=input_dtype)
        kept = x[~np.isnan(x)]
        expected_var = float(variance_reference(kept))
        expected_std = sqrt(expected_var)
        print(f"{input_dtype.__name__} to {work_dtype.__name__}, "
              f"data {x.tolist()}", flush=True)
        for function, reference, filtered_function in [
            (np.nanvar, expected_var, np.var),
            (np.nanstd, expected_std, np.std),
        ]:
            value = function(x, dtype=work_dtype)
            filtered = filtered_function(kept, dtype=work_dtype)
            print(f"  {function.__name__} {value}, expected {reference:.17g}, "
                  f"explicit filtering {filtered}", flush=True)


if __name__ == "__main__":
    main()
