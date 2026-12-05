"""Exercise the format-dependent pytest skip on an equal-precision stand-in."""
import numpy as np
import pytest
from numpy.fft.tests import test_helper

if __name__ == "__main__":
    with pytest.MonkeyPatch.context() as mp:
        mp.setattr(np,"longdouble",np.float64)
        with pytest.raises(pytest.skip.Exception):
            test_helper.test_frequency_bins_at_longdouble_limit()
    print("Binary64 long-double stand-in selected the platform skip")
