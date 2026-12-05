"""Compare non-scalar spacing dispatch with the public arithmetic protocol."""
import numpy as np


class SampleInterval:
    # A measurement wrapper may carry dtype metadata of its own.
    dtype = "time-interval"

    def __init__(self, value):
        self.value = value

    def __rmul__(self, length):
        return length * self.value


def reference(bins, n, d):
    return bins * (1.0 / (n * d))


if __name__ == "__main__":
    n=4
    for fn, bins in [(np.fft.fftfreq,np.array([0,1,-2,-1])),(np.fft.rfftfreq,np.array([0,1,2]))]:
        cases = [
            np.array([.25, .5, 1., 2.])[:len(bins)],
            np.ma.array([.25, .5, 1., 2.], mask=[False,True,False,False])[:len(bins)],
            np.array([[.25],[1.5]]),
            np.array([1+2j,3-4j,5+6j,7j])[:len(bins)],
            SampleInterval(.25),
        ]
        for spacing in cases:
            actual = fn(n, spacing)
            expected = reference(bins, n, spacing)
            np.testing.assert_equal(actual,expected)
            assert type(actual) is type(expected) and actual.dtype==expected.dtype
            if np.ma.isMaskedArray(actual):
                np.testing.assert_equal(actual.mask,expected.mask)
    print("Ten numeric array, broadcast, mask and custom scalar dispatch checks passed")
