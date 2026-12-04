import astropy
import numpy as np
from astropy import units as u
from astropy.time import Time
from astropy.timeseries import TimeSeries, aggregate_downsample


def show(label, counts, expected, reducer=None):
    start = Time("2025-01-01", scale="tai")
    series = TimeSeries(time=start + [0.25, 1.25, 4.25] * u.s, data={"counts": counts})
    print(f"{label} expected {expected}")
    try:
        result = aggregate_downsample(
            series,
            time_bin_start=start,
            time_bin_size=2 * u.s,
            n_bins=3,
            aggregate_func=reducer,
        )["counts"]
    except TypeError as error:
        print(f"  {type(error).__name__}: {error}")
        return
    values = result.value if isinstance(result, u.Quantity) else result.data
    mask = getattr(result, "mask", np.zeros(len(result), dtype=bool))
    actual = [None if missing else value.item() for value, missing in zip(values, mask)]
    print(f"  actual {actual}, dtype {result.dtype}")


print(f"Astropy {astropy.__version__}")
print("None represents a masked value; nan represents an unmasked NaN.")
first_bin = [100, 101]
counts = np.array(first_bin + [7], dtype=np.int8)
show("Default mean of int8 column", counts, [sum(first_bin) / len(first_bin), None, 7])
show("Sum of int8 column", counts, [sum(first_bin), None, 7], np.add)
quantity = u.Quantity(first_bin + [7], u.ct, dtype=np.int8)
show(
    "Default mean of integer Quantity",
    quantity,
    [sum(first_bin) / len(first_bin), np.nan, 7],
)
first_bin = [2**53, 1]
quantity = u.Quantity(first_bin + [7], u.ct, dtype=np.int64)
show("Sum of integer Quantity", quantity, [sum(first_bin), None, 7], np.add)
