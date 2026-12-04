import numpy as np


print(f"NumPy {np.__version__} ({np.version.git_revision})")
for dtype in (np.complex64, np.complex128, np.clongdouble):
    limits = np.finfo(dtype)
    direction = np.sqrt(limits.dtype.type(0.5))
    print(f"{np.dtype(dtype)}, expected component {direction:.16g}")
    for limit in ("max", "smallest_subnormal"):
        component = getattr(limits, limit)
        z = np.empty(1, dtype=dtype)
        z.real = component
        z.imag = component
        with np.errstate(over="ignore", under="ignore"):
            actual = np.sign(z)[0]
        magnitude = np.hypot(actual.real, actual.imag)
        value = np.format_float_scientific(component, precision=6)
        print(f"  {limit}={value}: sign={actual}, magnitude={magnitude:.16g}")
