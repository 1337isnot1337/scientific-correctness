from fractions import Fraction

import numpy as np


def exact_quantile(values, weights, probability):
    """Smallest observed support point attaining the requested probability."""
    counts = sorted((v, Fraction(w)) for v, w in zip(values, weights) if w > 0)
    target = Fraction(float(probability)) * sum(w for _, w in counts)
    total = Fraction(0)
    for value, weight in counts:
        total += weight
        if total >= target:
            return value
    raise ValueError("empty support or probability outside [0, 1]")


if __name__ == "__main__":
    print("NumPy", np.__version__, np.version.git_revision)
    values, counts = [10, 20], [4095, 1]
    for q in (np.float16(1), np.float64(1)):
        weighted = np.quantile(values, q, weights=counts, method="inverted_cdf")
        expanded = np.quantile(np.repeat(values, counts), q, method="inverted_cdf")
        print(type(q).__name__, "weighted", weighted, "expanded", expanded,
              "exact", exact_quantile(values, counts, q))
    counts = [2**54, 1]
    print("default float64 maximum",
          np.quantile(values, 1.0, weights=counts, method="inverted_cdf"),
          "exact", exact_quantile(values, counts, 1.0))
    dense = np.arange(4096)
    print("4096 unit weights, float16 maximum",
          np.quantile(dense, np.float16(1), weights=np.ones(4096), method="inverted_cdf"),
          "sample maximum", dense.max())
    for dtype, small, large in [(np.float16, 1, 2**26),
                                (np.float64, 2.0**-600, 2.0**600)]:
        values, counts = [0, 1, 2, 3, 4], [0, small, large, small, 0]
        for func in (np.quantile, np.nanquantile, np.percentile, np.nanpercentile):
            stop = 100 if "percentile" in func.__name__ else 1
            q = np.array([stop, stop / 2, 0], dtype=dtype)
            reference = [exact_quantile(values, counts, float(x) / stop) for x in q]
            observed = func(values, q, weights=counts, method="inverted_cdf")
            print(func.__name__, dtype.__name__, observed.tolist(), "exact", reference)
