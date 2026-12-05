"""Check signed and one-sided bins at the finite binary64 overflow boundary."""
from fractions import Fraction
import math

import numpy as np


def rounded(f):
    try:
        return float(f)
    except OverflowError:
        return math.inf if f > 0 else -math.inf


if __name__ == "__main__":
    max_float = Fraction(float(np.finfo(float).max))
    mismatches = []
    total = 0
    max_ulp = 0
    for n in (27, 31, 66, 69, 77, 89, 98, 113, 127, 203, 230, 255):
        for k in range(1, n//2 + 1):
            nominal = float(Fraction(k, n)/max_float)
            for spacing in (math.nextafter(nominal,0), nominal, math.nextafter(nominal,math.inf)):
                for d in (spacing, -spacing):
                    expected = rounded(Fraction(k, n)/Fraction(d))
                    with np.errstate(over="ignore"):
                        # At this index the full transform represents bin -k.
                        values = [np.fft.rfftfreq(n, d)[k], -np.fft.fftfreq(n, d)[n-k]]
                    for actual in values:
                        total += 1
                        if math.isfinite(actual) != math.isfinite(expected) or np.signbit(actual) != np.signbit(expected):
                            mismatches.append((n,k,d.hex(),float(actual).hex(),expected.hex()))
                        elif math.isfinite(actual):
                            actual_bits = int(np.float64(abs(actual)).view(np.uint64))
                            expected_bits = int(np.float64(abs(expected)).view(np.uint64))
                            max_ulp = max(max_ulp, abs(actual_bits - expected_bits))
    print(total, "binary64 overflow boundary checks;", len(mismatches), "sign or finiteness mismatches")
    print("Largest rounding error among finite matches:", max_ulp, "ULP")
    for finding in mismatches[:5]:
        print(finding)
    raise SystemExit(bool(mismatches) or max_ulp > 2)
