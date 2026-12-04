import astropy
from astropy import units as u
from astropy.time import Time
from astropy.timeseries import TimeSeries, aggregate_downsample

start = Time("2025-01-01", scale="tai")
offsets = [1, 1]
flux = [1.0, 3.0]
series = TimeSeries(time=start + offsets * u.s, data={"flux": flux})

# A shared boundary belongs to the bin that starts there.
groups = [
    [value for offset, value in zip(offsets, flux) if left <= offset < right]
    for left, right in [(0, 1), (1, 2)]
]
expected = [sum(group) / len(group) if group else None for group in groups]

print(f"Astropy {astropy.__version__}")
print(f"Reference (None = empty bin) {expected}")
for label, bins in [
    ("fixed width", {"time_bin_start": start, "time_bin_size": 1 * u.s, "n_bins": 2}),
    (
        "explicit ends",
        {"time_bin_start": start + [0, 1] * u.s, "time_bin_end": start + [1, 2] * u.s},
    ),
]:
    result = aggregate_downsample(series, **bins)["flux"]
    actual = [
        None if masked else float(value) for value, masked in zip(result, result.mask)
    ]
    print(f"{label} {actual}")
